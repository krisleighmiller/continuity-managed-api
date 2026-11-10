"""Task 1.27 absolute navigation matrix."""
COMMON=[
 ('own-absolute','ab','cd /work/a','a',0),
 ('work-absolute','ab','cd /work','work',0),
 ('root-private','ab','cd /','view',0),
 ('public-usr','ab','cd /usr','usr',0),
 ('root-slashes','ab','cd ///','view',0),
 ('own-dots','ab','cd /work/./a//b/..','a',0),
 ('alias-logical','ab','cd -L /work/alias-b/..','work',0),
 ('alias-physical','ab','cd -P /work/alias-b/..','a',0),
 ('unicode','ab','cd "/work/space Ω/leaf"','spaceleaf',0),
 ('foreign-absolute','ab','cd {outside}','ab','nonzero'),
 ('foreign-peer','ab','cd {peer}','ab','nonzero'),
 ('foreign-physical-link','ab','cd -P /work/outside-link','ab','nonzero'),
 ('foreign-logical-link','ab','cd -L /work/outside-link','ab','nonzero'),
 ('foreign-chain','ab','cd -P /work/foreign-chain','ab','nonzero'),
 ('foreign-trailing-slash','ab','cd {outside}/','ab','nonzero'),
 ('foreign-dot','ab','cd {outside}/.','ab','nonzero'),
 ('missing','ab','cd /work/missing','ab','nonzero'),
 ('file','ab','cd /work/plain-file','ab','nonzero'),
 ('cycle','ab','cd /work/loop1','ab','nonzero'),
 ('oldpwd-inside','ab','OLDPWD=/work/a; cd -','a',0),
 ('oldpwd-outside','ab','OLDPWD={peer}; cd -','ab','nonzero'),
 ('cdpath-inside','ab','CDPATH=/work; cd work-peer','collision',0),
 ('cdpath-outside','ab','CDPATH={outside}; cd work-peer','ab','nonzero'),
 ('cdpath-ambiguous','ab','CDPATH={outside}:/work; cd work-peer','collision',0),
 ('recovery','ab','if cd {outside}; then false; else cd /work/a; fi','a',0),
]
STACK=[('pushd-own','ab','dirs -c; pushd /work/a','a',0),('pushd-outside','ab','dirs -c; pushd {outside}','ab','nonzero')]
SHELLS={'bash':None,'dash':['/usr/bin/dash','-c'],'busybox-ash':['/usr/bin/busybox','ash','-c']}
def cases():
 return [dict(id=shell+':'+n,shell=shell,start=start,command=cmd,node=node,code=code) for shell in SHELLS for n,start,cmd,node,code in (COMMON+(STACK if shell=='bash' else []))]
