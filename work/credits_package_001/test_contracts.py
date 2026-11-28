"""No-write contract test runner."""
import serialize,json
if __name__=='__main__':
 a,c,s,r,f,p=serialize.load();d=serialize.make_draft(a,c);print(json.dumps(serialize.tests(d,s,r),indent=2))
