import json,re,sys,time,fcntl
P='$AIDBOT_DATA/'
txt=open('/tmp/batch_out.txt').read()
blocks=re.split(r'^### ',txt,flags=re.M)[1:]
c=json.load(open(P+'chainscan/candidates.json')) if True else []
names={}
for x in c: names[(x.get('mint_target') or x['token']).lower()]=x.get('name') or ''
seen=json.load(open(P+'seen.json'))
have={(x.get('contract') or '').lower() for x in seen}
now=time.strftime('%Y-%m-%d %H:%M CST',time.gmtime(time.time()+8*3600))
res={'ok':[],'partial':[],'unverified':[],'paid':[],'other':[]}
for b in blocks:
    lines=b.strip().splitlines()
    m=re.match(r'(\S*)\s*(0x[0-9a-f]{40})\s+(0x[0-9a-f]+)',lines[0])
    if not m: continue
    addr=m.group(2); nm=names.get(addr) or m.group(1).replace('_',' ') or '未命名'
    body=lines[1:]
    okn=[l for l in body if '已确认到账' in l]
    tx=[re.search(r"'(0x[0-9a-f]{64})'",l).group(1) for l in okn if re.search(r"'(0x[0-9a-f]{64})'",l)]
    if any('source_unverified' in l for l in body): kind='unverified'; st='跳过：源码未验证/查询失败（mint_many 规则B闸）'
    elif okn: kind='ok' if len(okn)==6 else 'partial'; st=f'已铸 {len(okn)}/6号各1份(已确认到账)'
    elif any('preview_fail' in l for l in body): kind='paid'; st='跳过：preview 失败（需付费/限额/未开）'
    elif not body: kind='other'; st='未完成/超时（不重发，待核）'
    else: kind='other'; st='无到账：'+body[0][:120]
    res[kind].append((nm,addr,len(okn),tx[:2]))
    if addr in have or kind=='unverified': continue
    e={'name':nm,'contract':addr,'token':addr,'type':'free_mint' if okn else 'free_mint_skip','status':st,'cost_usd':0,'time':now,'link':'https://bscscan.com/address/'+addr}
    if tx: e['tx']=tx
    seen.append(e)
if '--write' in sys.argv:
    with open(P+'seen.json.lock2','w') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX)
        cur=json.load(open(P+'seen.json'))
        ch={(x.get('contract') or '').lower() for x in cur}
        for e in seen:
            if e.get('contract') and e['contract'].lower() not in ch: cur.append(e)
        json.dump(cur,open(P+'seen.json.tmp','w'),ensure_ascii=False,indent=1)
        import os; os.replace(P+'seen.json.tmp',P+'seen.json')
json.dump(res,open('/tmp/batch_res.json','w'),ensure_ascii=False)
print({k:len(v) for k,v in res.items()})
