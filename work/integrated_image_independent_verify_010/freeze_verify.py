import verify as q
p=q.R/'work/integrated_development_image_010/PACKAGE_FREEZE.json';q.ck(q.fh(p)=='e4f8851665d51df84c6b3798715d60d4444b65dd32247135857bd289916916d6','package index pin');j=q.J('work/integrated_development_image_010/PACKAGE_FREEZE.json');after={}
for p,h in j['files'].items():
 after[p]=q.fh(q.R/p);q.ck(after[p]==h,'frozen package '+p)
q.put('package_freeze_verification.json',dict(status='PASS',freeze_sha256='e4f8851665d51df84c6b3798715d60d4444b65dd32247135857bd289916916d6',files=after,producer_freeze_received=True))
print('FINAL PACKAGE 17 PINS PASS')
