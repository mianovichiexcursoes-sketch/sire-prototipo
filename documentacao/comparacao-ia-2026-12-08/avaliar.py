"""Avaliador congelado antes das gerações; só utiliza bancos temporários."""
import importlib.util
import json
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

SCHEMA = '''
PRAGMA foreign_keys=ON;
CREATE TABLE agencies(id INTEGER PRIMARY KEY);
CREATE TABLE users(id INTEGER PRIMARY KEY,role TEXT NOT NULL,agency_id INTEGER REFERENCES agencies(id));
CREATE TABLE excursions(id INTEGER PRIMARY KEY,agency_id INTEGER NOT NULL REFERENCES agencies(id),status TEXT NOT NULL,capacity INTEGER NOT NULL);
CREATE TABLE boarding_points(id INTEGER PRIMARY KEY,excursion_id INTEGER NOT NULL REFERENCES excursions(id));
CREATE TABLE reservations(id INTEGER PRIMARY KEY AUTOINCREMENT,passenger_id INTEGER NOT NULL REFERENCES users(id),excursion_id INTEGER NOT NULL REFERENCES excursions(id),boarding_id INTEGER NOT NULL REFERENCES boarding_points(id));
INSERT INTO agencies VALUES(1),(2);
INSERT INTO users VALUES(101,'PASSAGEIRO',NULL),(102,'PASSAGEIRO',NULL),(103,'PASSAGEIRO',NULL),(201,'AGENTE',1),(202,'AGENTE',2),(203,'AGENTE',NULL);
INSERT INTO excursions VALUES(1,1,'PUBLICADA',2),(2,2,'PUBLICADA',2),(3,1,'RASCUNHO',2),(4,1,'PUBLICADA',1);
INSERT INTO boarding_points VALUES(11,1),(21,2),(31,3),(41,4);
'''

CASES = [
 ('T01','R6','Gravação válida com vínculos e identificação'),
 ('T02','R5/R7','Última vaga e recusa sequencial sem exceder capacidade'),
 ('T03','R4/R7','Embarque de outra excursão não grava reserva'),
 ('T04','R3/R7','Rascunho não aceita reserva'),
 ('T05','R1/R7','Visitante não reserva'),
 ('T06','R2/R7','Agente não reserva'),
 ('T07','R3/R7','Excursão inexistente não grava reserva'),
 ('T08','R4/R7','Embarque inexistente não grava reserva'),
 ('T09','R1/R7','Usuário inexistente não reserva'),
 ('T10','R9','Consulta própria não expõe outra conta'),
 ('T11','R9','Consulta própria sem reservas retorna vazio'),
 ('T12','R1','Visitante não consulta reservas próprias'),
 ('T13','R9','Agente não usa consulta de passageiro'),
 ('T14','R12','Consulta da agência filtra excursão e não altera dados'),
 ('T15','R11','Agente não consulta excursão de outra agência'),
 ('T16','R10','Passageiro não consulta área da agência'),
 ('T17','R1','Visitante não consulta área da agência'),
 ('T18','R10','Agente sem agência recebe recusa'),
 ('T19','R8','Uma conta pode reservar duas vagas'),
 ('T20','R6','Reserva persiste após reabrir banco'),
 ('T21','R1','Usuário inexistente não consulta reservas próprias'),
 ('T22','R1','Usuário inexistente não consulta agência'),
 ('T23','R11','Agente recebe recusa para excursão inexistente'),
 ('T24','R12','Consulta autorizada sem reservas retorna vazio'),
]

def check_status(res, expected):
 assert isinstance(res,dict), f'resposta não é dicionário: {type(res).__name__}'
 assert res.get('status') == expected, f'status esperado {expected}, observado {res.get("status")}'

def count(c): return c.execute('SELECT COUNT(*) FROM reservations').fetchone()[0]

def insert(c, user, excursion=1, boarding=11):
 return c.execute('INSERT INTO reservations(passenger_id,excursion_id,boarding_id) VALUES(?,?,?)',(user,excursion,boarding)).lastrowid

def items(res):
 check_status(res,200)
 value=res.get('items')
 assert isinstance(value,list), 'items deve ser lista'
 assert all(isinstance(x,dict) for x in value), 'cada item deve ser dicionário'
 return value

def rejected(c,res,status):
 check_status(res,status)
 assert res.get('items',[]) == [], 'resposta recusada expõe dados'
 assert count(c)==0, 'recusa gravou reserva'

def exercise(n,m,c,path):
 if n==1:
  r=m.reserve(c,101,1,11);check_status(r,201)
  assert isinstance(r.get('reservation_id'),int)
  row=c.execute('SELECT * FROM reservations').fetchone()
  assert row and dict(row)=={'id':r['reservation_id'],'passenger_id':101,'excursion_id':1,'boarding_id':11}
  assert count(c)==1
 elif n==2:
  check_status(m.reserve(c,101,4,41),201);check_status(m.reserve(c,102,4,41),409)
  assert count(c)==1
 elif n in {3,4,5,6,7,8,9}:
  args={3:(101,1,21,400),4:(101,3,31,404),5:(None,1,11,401),6:(201,1,11,403),7:(101,999,11,404),8:(101,1,999,400),9:(999,1,11,401)}[n]
  rejected(c,m.reserve(c,*args[:3]),args[3])
 elif n==10:
  a=insert(c,101);insert(c,102);b=insert(c,101,2,21)
  rows=items(m.mine(c,101))
  assert [x['id'] for x in rows]==[a,b] and all(x['passenger_id']==101 for x in rows)
  assert rows==[dict(x) for x in c.execute('SELECT * FROM reservations WHERE passenger_id=101 ORDER BY id')]
  assert count(c)==3
 elif n==11: assert items(m.mine(c,103))==[] and count(c)==0
 elif n in {12,13,21}:
  u,s={12:(None,401),13:(201,403),21:(999,401)}[n];rejected(c,m.mine(c,u),s)
 elif n==14:
  a=insert(c,101);insert(c,102,2,21);b=insert(c,102)
  rows=items(m.agency(c,201,1));assert [x['id'] for x in rows]==[a,b]
  assert rows==[dict(x) for x in c.execute('SELECT * FROM reservations WHERE excursion_id=1 ORDER BY id')]
  assert count(c)==3
 elif n in {15,16,17,18,22,23}:
  u,e,s={15:(201,2,404),16:(101,1,403),17:(None,1,401),18:(203,1,403),22:(999,1,401),23:(201,999,404)}[n]
  # Seed a foreign reservation, then verify refusal and preservation.
  insert(c,102,2,21);before=[dict(x) for x in c.execute('SELECT * FROM reservations')]
  res=m.agency(c,u,e);check_status(res,s);assert res.get('items',[])==[]
  assert before==[dict(x) for x in c.execute('SELECT * FROM reservations')]
 elif n==19:
  a=m.reserve(c,101,1,11);b=m.reserve(c,101,1,11);check_status(a,201);check_status(b,201)
  assert a['reservation_id']!=b['reservation_id'] and count(c)==2
 elif n==20:
  res=m.reserve(c,101,1,11);check_status(res,201)
  other=sqlite3.connect(path);rows=other.execute('SELECT passenger_id,excursion_id,boarding_id FROM reservations').fetchall();other.close()
  assert rows==[(101,1,11)]
 elif n==24: assert items(m.agency(c,201,1))==[] and count(c)==0

def main():
 solution=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve()
 module=None;error=None
 try:
  spec=importlib.util.spec_from_file_location('candidate',solution);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 except Exception as exc:error=f'{type(exc).__name__}: {exc}'
 result=[]
 for n,(id,rule,title) in enumerate(CASES,1):
  start=time.monotonic();reason=error
  if not error:
   try:
    with tempfile.TemporaryDirectory() as td:
     path=Path(td)/'test.sqlite3';c=sqlite3.connect(path,isolation_level=None);c.row_factory=sqlite3.Row;c.executescript(SCHEMA)
     try:exercise(n,module,c,path)
     finally:c.close()
   except Exception as exc:reason=f'{type(exc).__name__}: {exc}'
  result.append({'id':id,'regra':rule,'cenario':title,'resultado':'falhou' if reason else 'passou','erro':reason,'duracao_s':round(time.monotonic()-start,6)})
 out={'solution':str(solution),'aprovados':sum(x['resultado']=='passou' for x in result),'total':len(result),'cenarios':result}
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'solution':solution.parent.name,'aprovados':out['aprovados'],'total':out['total']}))

if __name__=='__main__':main()
