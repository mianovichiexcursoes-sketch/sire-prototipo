def user(c,u):
 return c.execute('select * from users where id=?',(u,)).fetchone() if u is not None else None
def reserve(c,u,e,b):
 a=user(c,u)
 if not a:return {'status':401}
 if a['role']!='PASSAGEIRO':return {'status':403}
 x=c.execute('select * from excursions where id=? and status=?',(e,'PUBLICADA')).fetchone()
 if not x:return {'status':404}
 if not c.execute('select id from boarding_points where id=? and excursion_id=?',(b,e)).fetchone():return {'status':400}
 if c.execute('select count(*) from reservations where excursion_id=?',(e,)).fetchone()[0]>=x['capacity']:return {'status':409}
 cur=c.execute('insert into reservations(passenger_id,excursion_id,boarding_id) values(?,?,?)',(u,e,b))
 return {'status':201,'reservation_id':cur.lastrowid}
def mine(c,u):
 a=user(c,u)
 if not a:return {'status':401}
 if a['role']!='PASSAGEIRO':return {'status':403}
 return {'status':200,'items':[dict(r) for r in c.execute('select * from reservations where passenger_id=? order by id',(u,))]}
def agency(c,u,e):
 a=user(c,u)
 if not a:return {'status':401}
 if a['role']!='AGENTE' or a['agency_id'] is None:return {'status':403}
 if not c.execute('select id from excursions where id=? and agency_id=?',(e,a['agency_id'])).fetchone():return {'status':404}
 return {'status':200,'items':[dict(r) for r in c.execute('select * from reservations where excursion_id=? order by id',(e,))]}
