"""In-memory mutation tests and read-only integration replay; no product output."""
import copy,importlib.util,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import publish_draft_checkpoint_017 as pub
from draft_checkpoint_009 import append_seven
from draft_checkpoint_007 import check_text,preflight
from draft_checkpoint import require,sha,json_bytes
OUT='qa/logs/draft_checkpoint_017_tests.json'

def run():
    inputs,outputs,cat,pf=pub.build_checkpoint()
    for p,b in outputs.items():require((ROOT/p).read_bytes()==b,'Deterministic persisted replay '+p)
    result=pub.assemble_current();_,previous,rows,records,added,frozen,sim=result
    pins=json.loads((ROOT/pub.PINS).read_bytes())
    authored=[(p,pins['files'][p],json.loads((ROOT/p).read_bytes())) for p in pins['authored']]
    review=json.loads((ROOT/pub.REVIEW).read_bytes());tests=[]
    def reject(name,fn):
        try:fn()
        except (ValueError,KeyError,TypeError) as e:tests.append(dict(test=name,result='PASS_REJECTED',diagnostic=str(e)));return
        raise AssertionError('Mutation accepted: '+name)
    def append(a=authored,r=review,old=previous['records']):return append_seven(old,rows,a,r,pub.REVIEW,pins['files'][pub.REVIEW])
    for name,mutate in [
      ('wording',lambda a,r:a[0][2]['entries'][0].update(draft_text='x')),
      ('duplicate_authored_ID',lambda a,r:a[0][2]['entries'].append(copy.deepcopy(a[0][2]['entries'][0]))),
      ('authored_approval',lambda a,r:a[0][2].update(human_approval=True)),
      ('review_approval',lambda a,r:r.update(human_approval=True)),
      ('reviewed_source',lambda a,r:r['entries'][0]['source_record'].update(raw_value='wrong')),
      ('review_hash',lambda a,r:r['entries'][0].update(wording_sha256='0'*64)),
      ('entry_selected',lambda a,r:r['entries'][0].update(selected_for_build=True)),
      ('unjoined_styles',lambda a,r:r['entries'][0].update(styles=[4])),
      ('unjoined_profiles',lambda a,r:r['entries'][0].update(profiles=[])),
      ('unjoined_width',lambda a,r:r['entries'][0].update(unknown_route_actual_width=10)),
      ('conditional_styles',lambda a,r:r['entries'][4].update(styles=[4])),
      ('semantic_defect',lambda a,r:r['entries'][0].update(confirmed_semantic_defect=True)),
      ('authored_source',lambda a,r:a[0][2]['entries'][0]['source_record'].update(raw_value='wrong')),
      ('source_hash',lambda a,r:r['entries'][0].update(source_raw_line_sha256='0'*64)),
      ('wrong_authored_path',lambda a,r:r.update(authored_path='wrong'))]:
        a=copy.deepcopy(authored);r=copy.deepcopy(review);mutate(a,r);reject(name,lambda:append(a,r))
    reject('existing_ID_supersession',lambda:append(old=previous['records']+[added[0]]))
    for name,identity,source,text in [
      ('empty','global_en:X','a',''),('control_drop','global_en:X','a\\n<0.8>b','ab'),
      ('blank_row_drop','global_en:X','a\\n\\nb','a\\nb'),('quotes','global_en:X','a"b','ab'),
      ('nbsp','global_en:X','a\u00a0b','a b'),('numeric','global_en:X','2','3'),
      ('percent_new_ID','global_en:X','1%','1%'),
      ('percent_missing','global_en:STAT_STUNTMEN_ACCURACY','%','x'),
      ('wrong_decade','global_en:FILM_EFFECT_50S','Fifties','60'),
      ('broad_decade','global_en:X','Fifties','50')]:
        reject(name,lambda:check_text(identity,source,text))
    reject('duplicate_current_ID',lambda:preflight((ROOT/previous['source_path']).read_bytes(),rows,records+[records[0]]))
    raw=bytearray((ROOT/previous['source_path']).read_bytes());raw[rows[0]['line_offset']]^=1
    reject('source_byte_corruption',lambda:preflight(bytes(raw),rows,records))
    require(len(pf['untouched_source_ids'])==83 and frozen['raw_source_rows']==120,'Separated raw denominators')
    require(cat['explicit_current_wording_supersessions']==previous['explicit_current_wording_supersessions'],'No new supersessions')
    require(pf['protected_token_count']==874,'All protected controls retained')
    require(all(next(x for x in records if x['id']==r['id'])==r for r in previous['records']),'Prior1025 exact record equality')
    require(frozen['current_wordings_absent']==37,'Frozen current missing37')
    # Fixed review pins include full EN/FR/DE screens, research, controls and consumer evidence.
    fixed='work/remaining_source_wording_review_001/fixed_pins.json'
    readpins=json.loads((ROOT/fixed).read_bytes())
    for p,h in readpins.items():require(sha((ROOT/p).read_bytes())==h,'Review fixed input '+p)
    commands=[['work/remaining_source_wording_review_001/verify_review.py'],['work/credits_package_replay_001/replay.py','--verify']]
    replay=[]
    for cmd in commands:
        process=subprocess.run([sys.executable,'-B',*cmd],cwd=ROOT,capture_output=True)
        require(process.returncode==0,'Replay failed '+str(cmd)+' '+process.stderr.decode(errors='replace'))
        replay.append(dict(command=['python','-B',*cmd],returncode=0,stdout_sha256=sha(process.stdout),stderr_sha256=sha(process.stderr)))
    extras=['workspace/tests/run_draft_checkpoint_017_tests.py',fixed,'work/remaining_source_wording_review_001/verify_review.py','work/credits_package_replay_001/replay.py']
    codepins=dict(inputs.hashes);codepins.update({p:sha((ROOT/p).read_bytes()) for p in extras});codepins.update(readpins)
    return dict(status='PASS',tests_run=len(tests),failures=0,errors=0,skipped=0,mutation_tests=tests,
        persisted_replay={p:sha(b) for p,b in outputs.items()},review_replay=replay,tested_source_sha256=codepins,
        primary=1032,prior_records_unchanged=1025,appended=7,raw_source83=True,frozen995_raw120=True,
        biography119_credits80_separate=True,save_alias14_excluded=True,game_output_created=False,human_approval=False,release_eligible=False)

if __name__=='__main__':
    report=json_bytes(run());p=ROOT/OUT
    if '--verify' in sys.argv:require(p.read_bytes()==report,'Test report drift')
    else:
        with p.open('xb') as f:f.write(report)
    print(json.dumps(dict(status='PASS',path=OUT,sha256=sha(report))))
