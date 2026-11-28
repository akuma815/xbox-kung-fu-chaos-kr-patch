"""Default plan mode is read-only, including no report creation. Emission needs later authorization."""
import argparse,ast,contextlib,copy,hashlib,json,mmap,os,pathlib,struct,sys
sys.dont_write_bytecode=True
from core import ck,digest,validate,stream,HashSink
from verify_persisted import verify_bytes
W=pathlib.Path(__file__).resolve().parent
R=W.parents[1]
PLAN_DIR='work/jambanner_iso_integration_plan_001'
SEALS={'PLAN.json':'55831a11fb57a12f0a881eaf3a4d85471596dbd0aca8eb6868160bed5d8b6a3d','CHECKS.json':'8202c80398878d90f4188dbff8ac5d49e9671aa868fae16875cd357b93724069','plan.py':'7dd33e4f3f1be98851f738942c2c56231bd0f0f95329a319d660cd5e441d9e71','README.md':'35bbffb28fe4e9a6a628cdf47347021930a5a1094e2ac20f7dee209fa0de6771'}
def read(p):return json.loads(pathlib.Path(p).read_bytes())
EXTERNAL_READS=set()
def safe(p, external=False):
    p=pathlib.Path(p);p=p if p.is_absolute() else R/p;p=p.resolve()
    ck(p.is_relative_to(R.resolve()) or (external and str(p) in EXTERNAL_READS),'outside project')
    ck(not any(x in str(p).lower() for x in ('qcow','eeprom','.vhd','xbox_hdd')),'forbidden save/device')
    return p
def sha(p):
    h=hashlib.sha256()
    with safe(p,external=True).open('rb') as f:
        for b in iter(lambda:f.read(8<<20),b''):h.update(b)
    return h.hexdigest()
def rehash(pins):
    for p,h in pins.items():ck(sha(p)==h,'missing/stale dependency: '+str(p))
def load():
    for n,h in SEALS.items():ck(sha(R/PLAN_DIR/n)==h,'frozen plan seal '+n)
    plan=read(R/PLAN_DIR/'PLAN.json');checks=read(R/PLAN_DIR/'CHECKS.json')
    EXTERNAL_READS.clear();EXTERNAL_READS.update(str(pathlib.Path(p).resolve()) for p in checks['pins'] if not pathlib.Path(p).resolve().is_relative_to(R.resolve()))
    pins={str(safe(p,external=True)):h for p,h in checks['pins'].items()};ck(len(pins)==6008,'exact historical pin population')
    for n,h in SEALS.items():pins[str(safe(R/PLAN_DIR/n))]=h
    sealpath=safe(W/'PACKAGE_FREEZE.json');sealraw=sealpath.read_bytes();seal=json.loads(sealraw)
    pins[str(sealpath)]=digest(sealraw)
    ck(set(seal['files'])=={'build.py','core.py','verify_persisted.py','test_contracts.py','README.md','INITIAL_PREPARATION_FREEZE.json'},'exact builder seal population')
    for n,d in seal['files'].items():
        p=safe(W/n);ck(p.parent==W and p.stat().st_size==d['bytes'],'builder seal bounds/size');pins[str(p)]=d['sha256']
    return plan,checks,pins

def absent(checks):
    ck(len(checks['retired_paths'])==15,'retired count')
    for p in checks['retired_paths']:ck(not safe(p).exists(),'retired image restored')
    ck(not (R/'build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso').exists(),'015 unexpectedly restored')
def graph(plan,pins):
    base=read(safe(plan['base_graph']['path']));ck(sha(plan['base_graph']['path'])==plan['base_graph']['sha256'],'base graph pin')
    writes=sorted(base['writes']+plan['additional_writes'],key=lambda w:w['offset'])
    ck(len(base['writes'])==5781 and len(writes)==5782,'writer population')
    intro=read(safe('workspace/text/translation/nc_intro_iso017_development_selection_001.json'))
    appends=[]
    for a in base['appends']+plan['additional_appends']:
        name=a['writer']
        if name.endswith('sector padding'):raw=bytes(a['size'])
        else:
            path=plan['payload_path'] if name==plan['target'] else intro['payload']['path'] if name=='video/nc_intro_en.wmv' else base['selected_inputs'][name][0]
            p=safe(path);ck(pins.get(str(p))==a['sha256'],'append lacks exact full-input pin');raw=p.read_bytes()
        ck(len(raw)==a['size'] and digest(raw)==a['sha256'],'append hash/size');appends.append((a,raw))
    protected=[(32768,67584),(3472615424,3478065152),tuple(plan['original_allocation'])]
    return writes,appends,protected

def parsers(pins):
    p=safe('work/integrated_image_independent_verify_017/verify.py');ck(str(p) in pins,'parser unpinned')
    code=ast.parse(p.read_text());ns=dict(ck=ck,j=read,R=R,SS=3478323200,H=digest,hashlib=hashlib,struct=struct,V='video/nc_intro_en.wmv')
    nodes=[n for n in code.body if isinstance(n,ast.FunctionDef) and n.name in ('fs','filehash','reconstruct015')]
    ck(len(nodes)==3,'parser interface');exec(compile(ast.Module(body=nodes,type_ignores=[]),'<pinned historical parser>','exec'),ns);return ns

def verify_media(source,target,baseline,plan,checks,ns):
    tree,ext=ns['fs'](target);oldtree,_=ns['fs'](baseline);expected=copy.deepcopy(oldtree)
    expected[plan['target']].update(sector=plan['additional_appends'][0]['offset']//2048,size=plan['additional_appends'][0]['size'])
    ck(tree==expected and len(tree)==423 and all(0<=a<=z<=len(target) for a,z,n in ext),'full tree/extents')
    rows={r['path']:r['sha256'] for r in checks['logical_files']};ck(len(rows)==400,'file denominator')
    for name,e in tree.items():
        if e['attr']&16:continue
        ck(ns['filehash'](target,e)==rows[name],'logical file '+name)
        if name!=plan['target']:ck(ns['filehash'](baseline,oldtree[name])==rows[name],'399 baseline complement')
    e=tree[plan['target']];raw=target[e['sector']*2048:e['sector']*2048+e['size']]
    audit=read(safe('work/jambanner_native_independent_001/result.json'))
    ck(digest(raw)==audit['sha256']==plan['additional_appends'][0]['sha256'],'actual extracted media binding')
    ck(audit['decoded_pictures']==209 and len(audit['no_picture_positions'])==23 and audit['audio_objects']==22 and audit['ASF_packet_count']==58 and audit['explicit_padding_all'],'media audit scope')
    a,z=plan['original_allocation'];ck(source[a:z]==target[a:z]==baseline[a:z],'old JAM allocation')
    return {'entries':423,'logical_files':400,'unchanged_vs017':399,'nc_intro_exact':True,'actual_extracted_media_sha256':digest(raw),'runtime':'NOT_RUN'}

def authorize(path,plan):
    ck(path is not None,'later JAM-specific authorization record required')
    p=safe(path);raw=p.read_bytes();a=json.loads(raw)
    ck(a.get('schema')=='jambanner_development_authorization_v1','authorization schema')
    ck(a.get('output')==plan['proposed_output'] and a.get('payload_sha256')==plan['additional_appends'][0]['sha256'],'authorization exact scope')
    ck(a.get('development_only') is True and a.get('release_eligible') is False and a.get('activate') is False,'non-distribution/no activation policy')
    ck(a.get('wording_layout')=='UNAPPROVED' and a.get('bounded_unreviewed_presentation_exception') is True,'explicit development exception')
    ck(isinstance(a.get('user_authorization_quote'),str) and a['user_authorization_quote'].strip() and isinstance(a.get('source_message_id'),str) and a['source_message_id'].strip(),'traceable human authorization evidence required')
    return p,digest(raw)

def baseline_identity(pins):
    baseline=safe('build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso')
    ck(pins.get(str(baseline))=='36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4','exact pinned017 comparison identity')
    return baseline

def output_available(target):
    ck(not target.exists() and not target.with_suffix('.verification.json').exists(),'occupied output/report')
    ck(not target.parent.exists(),'dedicated output directory must be unoccupied')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--emit',action='store_true');ap.add_argument('--authorization');args=ap.parse_args()
    ck(not sys.flags.optimize,'optimization forbidden');plan,checks,pins=load();target=safe(plan['proposed_output']);report=target.with_suffix('.verification.json')
    output_available(target)
    ck(args.emit or args.authorization is None,'authorization only with emission')
    if args.emit:
        p,h=authorize(args.authorization,plan);pins[str(p)]=h
    absent(checks);rehash(pins);writes,apps,protected=graph(plan,pins);ns=parsers(pins)
    baseline=baseline_identity(pins)
    with contextlib.ExitStack() as stack:
        def mapped(p):
            f=stack.enter_context(safe(p).open('rb'));return stack.enter_context(mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ))
        source=mapped(plan['source']['path']);base=mapped(baseline)
        ck(len(base)==3486926848,'017 EOF')
        ck(ns['reconstruct015'](source,read(R/'build/poc_integrated_1014_015/expected_writes.json'))==checks['historical015_reconstructed_sha256'],'historical015 in-memory provenance')
        validate(source,plan['source']['bytes'],writes,apps,plan['output_bytes'],protected)
        if not args.emit:
            got=stream(source,plan['source']['bytes'],writes,apps,plan['output_bytes'],HashSink(),protected)
            ck(got==plan['prospective_sha256'],'prospective full hash');rehash(pins);absent(checks)
            print(json.dumps({'status':'PASS_DRY_RUN_NO_FILES_CREATED','sha256':got,'pins_checked_pre_and_post':len(pins),'iso_emitted':False}));return
        # No old ISO is a construction input. mkdir/exclusive open fail closed.
        target.parent.mkdir(exist_ok=False)
        with target.open('xb') as sink:
            got=stream(source,plan['source']['bytes'],writes,apps,plan['output_bytes'],sink,protected);sink.flush();os.fsync(sink.fileno())
        ck(got==plan['prospective_sha256'],'emitted hash')
        actual=mapped(target)
        result=verify_bytes(source,actual,plan['source']['bytes'],writes,apps,plan['output_bytes'],plan['source']['sha256'],plan['prospective_sha256'],protected)
        result.update(verify_media(source,actual,base,plan,checks,ns))
        rehash(pins);absent(checks);ck(sha(target)==plan['prospective_sha256'],'final persisted hash')
        result.update(status='PASS_STATIC_DEVELOPMENT_ONLY_NOT_SELECTED',pins_before_and_after=pins,development_only=True,release_eligible=False,wording_layout='UNAPPROVED',selected=False)
        with report.open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
        print(json.dumps({'status':result['status'],'path':str(target),'sha256':got}))
if __name__=='__main__':main()
