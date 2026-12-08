"""Diagramas documentais da versão 720dc3e; não altera código nem banco."""
import ast
import html
import json
import subprocess
from pathlib import Path
q = lambda s: json.dumps(s, ensure_ascii=False)

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'diagramas'
OUT.mkdir(exist_ok=True)
REV = '720dc3e31bbf0db343ed66758dce565bcb1656d8'
source = subprocess.check_output(['git', 'show', REV+':sire/models.py'], cwd=ROOT, text=True)
tree = ast.parse(source)
models = {}
for n in tree.body:
    if not isinstance(n, ast.ClassDef) or not any(ast.unparse(b) in ('models.Model', 'ArquivoPrivado') for b in n.bases):
        continue
    if n.name == 'ArquivoPrivado':
        continue
    fields = []
    for a in n.body:
        if not isinstance(a, ast.Assign) or not isinstance(a.value, ast.Call) or not isinstance(a.targets[0], ast.Name):
            continue
        typ = ast.unparse(a.value.func)
        if not typ.startswith('models.'):
            continue
        kw = {k.arg: ast.literal_eval(k.value) for k in a.value.keywords if isinstance(k.value, ast.Constant)}
        target = ast.unparse(a.value.args[0]).strip("'\"") if typ.endswith(('ForeignKey', 'OneToOneField')) else None
        fields.append({'name': a.targets[0].id, 'type': typ.removeprefix('models.'), 'target': target, 'null': kw.get('null', False)})
    models[n.name] = fields
models['User'] = [{'name': x, 'type': t, 'target': None, 'null': False} for x, t in [('id','PK'),('username','String'),('email','String'),('is_staff','Boolean')]]
assert len(models) == 14
relations = []
for name, fields in models.items():
    for f in fields:
        if f['target']:
            relations.append((name, f['target'], f['name'], f['null'], f['type']=='OneToOneField'))

def write_graph(name, body, title):
    base = OUT/name
    direction = 'LR' if name.startswith('uc-') or name.endswith('-ocupacao') else 'TB'
    code = 'digraph G {\ngraph [rankdir='+direction+', bgcolor="white", pad="0.12", nodesep="0.35", ranksep="0.7", dpi=180, splines=polyline];\nnode [fontname="Arial", fontsize=12];\nedge [fontname="Arial", fontsize=10, labelfontsize=9, arrowsize=0.7];\n'+body+'\n}\n'
    base.with_suffix('.dot').write_text(code)
    subprocess.run(['dot','-Tpng',str(base.with_suffix('.dot')),'-o',str(base.with_suffix('.png'))],check=True)
    subprocess.run(['dot','-Tpdf',str(base.with_suffix('.dot')),'-o',str(base.with_suffix('.pdf'))],check=True)
    return {'arquivo':name,'titulo':title}

UC = {
1:'Cadastrar passageiro',2:'Autenticar usuário',3:'Consultar catálogo',4:'Pesquisar excursões',5:'Consultar detalhes',6:'Cadastrar excursão',7:'Editar excursão',8:'Cadastrar embarque',9:'Publicar excursão',10:'Realizar reserva',11:'Selecionar embarque',12:'Consultar minhas reservas',13:'Consultar reservas da agência',14:'Consultar passageiros',15:'Definir ônibus do pacote',16:'Selecionar assento',17:'Manter modelo de ônibus',18:'Manter local de embarque',19:'Registrar e liberar venda externa',20:'Favoritar excursão',25:'Completar dados do viajante',26:'Emitir lista de passageiros',27:'Registrar comprovação da viagem',28:'Cadastrar agência',29:'Enviar comprovantes',30:'Analisar agência',31:'Consultar própria conta',32:'Consultar código de recuperação',33:'Alterar própria senha',34:'Recuperar acesso por código',35:'Recuperar por e-mail configurado'}
groups = [
('uc-acesso','Acesso e própria conta',[1,2,31,32,33,34,35],{'Visitante':[1,2,34,35],'Passageiro':[31,32,33],'Agente':[31,32,33],'Administrador':[31,32,33]}),
('uc-passageiro','Consulta e operações do passageiro',[3,4,5,10,11,12,16,20,25],{'Visitante':[3,4,5],'Passageiro':[3,4,5,10,11,12,16,20,25]}),
('uc-agente','Gestão de excursões e ocupação',[6,7,8,9,15,17,18,19],{'Agente':[6,7,8,9,15,17,18,19]}),
('uc-verificacao','Consultas e verificação de agências e viagens',[13,14,26,27,28,29,30],{'Visitante':[28],'Agente':[13,14,26,27,29],'Administrador':[30]})]
index=[]
for name,title,ucs,actors in groups:
    parts=[]
    for a in actors:parts.append(a+' [shape=box, label='+q('«ator»\n'+a)+'];')
    parts.append('subgraph cluster_sire { label="SIRE — '+title+'"; color="#888888";')
    for i in ucs:
        style=',style="dashed"' if i==35 else ''
        parts.append(f'u{i} [shape=ellipse,label='+q(f'UC{i:02d}\n{UC[i]}')+style+'];')
    parts.append('}')
    for a, ns in actors.items():
        parts.extend(f'{a} -> u{i} [dir=none];' for i in ns)
    if name=='uc-passageiro':
        parts += ['u10 -> u11 [style=dashed,constraint=false,label="«include»"];','u16 -> u10 [style=dashed,constraint=false,label="«extend»\\n[com mapa]"];']
    index.append(write_graph(name,'\n'.join(parts),title))

views=[
('viagem','Excursões, ônibus e embarques',['Excursao','ModeloOnibus','LocalEmbarque','PontoEmbarque','Assento'],['Agencia']),
('ocupacao','Reservas, vendas externas e favoritos',['Reserva','VendaExterna','Favorito'],['User','Excursao','PontoEmbarque','Assento']),
('verificacao','Contas, agências e documentos cadastrais',['User','PerfilUsuario','Agencia','ComprovanteAgencia'],[]),
('arquivos','Fotos e comprovação de viagem',['FotoExcursao','ComprovacaoViagem'],['User','Excursao'])]
covered=set()
for kind in ['classes','relacional']:
    for slug,title,focus,refs in views:
        parts=[]
        included=set(focus+refs)
        for name in focus+refs:
            rows=[]
            if name in focus:
                rows.append('id : PK')
                fields=models[name]
                if kind=='classes':
                    fields=[f for f in fields if f['target'] or f['name'] in ['nome','username','email','is_staff','tipo','status','titulo','capacidade','numero','andar','data_saida','data_reserva','nome_viajante','cpf','rg_numero','assinatura_lista','drive_id','poltronas_andar_1','poltronas_andar_2']]
                for f in fields:
                    if f['name']=='id':continue
                    rows.append(f['name']+' : '+(('FK' if kind=='relacional' else 'ref.') if f['target'] else f['type'])+(' [0..1]' if f['null'] else ''))
                if name in ['ComprovanteAgencia','ComprovacaoViagem'] and kind=='relacional':
                    rows += ['arquivo : Binary (herdado)','nome_arquivo : String (herdado)','tipo_arquivo : String (herdado)']
            else:rows=['«ref.»']
            bg='#ffffff' if name in focus else '#eeeeee'
            label='<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="5" BGCOLOR="'+bg+'"><TR><TD><B>'+html.escape(name)+'</B></TD></TR><TR><TD ALIGN="LEFT">'+'<BR ALIGN="LEFT"/>'.join(html.escape(x) for x in rows)+'</TD></TR></TABLE>'
            parts.append(name+' [shape=plain,label=<'+label+'>];')
        for a,b,field,optional,one in relations:
            if a in focus and b in included:
                head='0..1' if optional else '1'
                tail='0..1' if one else '0..*'
                parts.append(a+' -> '+b+' [label='+q(field)+',headlabel='+q(head)+',taillabel='+q(tail)+',labeldistance=2.5,labelangle=30];')
                if kind=='relacional':covered.add((a,b,field))
        index.append(write_graph(kind+'-'+slug,'\n'.join(parts),('Classes — ' if kind=='classes' else 'Relacional — ')+title))
assert covered=={(a,b,f) for a,b,f,_,_ in relations},set((a,b,f) for a,b,f,_,_ in relations)-covered
(OUT/'indice.json').write_text(json.dumps({'codigo':REV,'figuras':index,'classes':list(models),'relacoes':[{'origem':a,'destino':b,'campo':f,'opcional':opt,'um_para_um':one} for a,b,f,opt,one in relations],'nota':'Classes: atributos centrais; relacional: campos declarados e arquivo herdado. User simplificado; vistas compartilham referências. UC35 é condicional e não comprova envio real.'},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'figuras':len(index),'entidades':len(models),'relacoes_cobertas':len(covered)},ensure_ascii=False))
