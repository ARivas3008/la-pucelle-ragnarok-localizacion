#!/usr/bin/env python3
"""Fail-closed economy guard for the JP PSN build. Inputs are local user files.
The interpreter executes the original linear MIPS price routine and transaction
arithmetic, with separately pinned, verified 64-bit arithmetic helper contracts.
It does not simulate shop UI, RNG or complete gameplay.
"""
import hashlib, struct
MASK=(1<<32)-1
SECTIONS={
 'item_lookup':(620004,620096),'item_constructor':(176636,179428),
 'price':(620096,620332),'buy_display_confirm':(343632,345020),
 'buy_charge':(345168,345552),'try_and_buy':(346788,347104),
 'buy_inventory_commit':(347452,347520),'sell_commit':(348160,348324),
 'inventory_insert':(179572,179712),'inventory_remove':(179712,180060),
 'stock_insert':(180060,180188),'stock_remove':(180296,180380),
 'mul64':(394648,394692),'div64':(396380,397600),
}
JP_ELF='b9c20a10e75af33ad435b552772d0526829b5fb5f55d6d5537d91a4e2dc09066'
def sha(b):return hashlib.sha256(b).hexdigest()
def u32(b,o):return struct.unpack_from('<I',b,o)[0]
def signed(x,n=32):return x-(1<<n) if x&(1<<(n-1)) else x
def truncdiv(a,b):return (abs(a)//abs(b))*(1 if a*b>=0 else -1)
def check_kis(jp,es):
    assert len(jp)==len(es)==8+253*148+4, 'kis size'
    assert jp[:8]==es[:8] and jp[-4:]==es[-4:], 'kis header/tail'
    prices=[]
    for i in range(253):
        o=8+i*148
        assert jp[o+78:o+148]==es[o+78:o+148],f'kis record {i}: gameplay metadata differs'
        p=struct.unpack_from('<i',jp,o+80)[0]
        assert p>0,f'JP base price {i}'
        prices.append(p)
    return prices
def code_guard(jp,es):
    assert sha(jp)==JP_ELF,'wrong decrypted Japanese EBOOT'
    out={}
    for name,(a,b) in SECTIONS.items():
        assert jp[a:b]==es[a:b],f'native code changed: {name}'
        out[name]={'start':a,'end_exclusive':b,'sha256':sha(jp[a:b])}
    return out
class CPU:
    def __init__(self,elf,base):
        self.elf=elf;self.base=base;self.r=[0]*32;self.mem={}
    def read(self,a,n):return sum(self.mem.get(a+i,0)<<(i*8) for i in range(n))
    def write(self,a,n,x):
        for i in range(n):self.mem[a+i]=(x>>(8*i))&255
    def step(self,pc):
        w=u32(self.elf,pc);o=w>>26;s=(w>>21)&31;t=(w>>16)&31;d=(w>>11)&31;sh=(w>>6)&31;im=signed(w&65535,16)
        r=self.r;v=None;dst=t
        if o==0:
            dst=d;f=w&63
            if f==0:v=r[t]<<sh
            elif f==3:v=signed(r[t])>>sh
            elif f==33:v=r[s]+r[t]
            elif f==35:v=r[s]-r[t]
            elif f==43:v=int(r[s]<r[t])
            else:raise AssertionError(('R',pc,f))
        elif o==9:v=r[s]+im
        elif o==15:v=(w&65535)<<16
        elif o in (32,33,35,36):
            n={32:1,33:2,35:4,36:1}[o];v=self.read((r[s]+im)&MASK,n)
            if o in (32,33):v=signed(v,n*8)
        elif o==43:self.write((r[s]+im)&MASK,4,r[t])
        else:raise AssertionError(('opcode',pc,o))
        if v is not None and dst:r[dst]=v&MASK
        assert r[0]==0
    def linear(self,a,b):
        for pc in range(a,b,4):self.step(pc)
    def price(self,price,level,mods,bonus):
        p=0x10000;self.r[4]=p;self.r[29]=0x20000
        self.write(p,4,price);self.write(p+42,2,level)
        for i,x in enumerate(mods):self.write(p+130+i,1,x)
        for i,x in enumerate(bonus):self.write(p+138+i,1,x)
        pc=620096
        while pc<620332:
            w=u32(self.elf,pc)
            if w>>26==3:
                self.r[31]=(pc+self.base+8)&MASK
                self.step(pc+4)
                a=signed(self.r[4]|(self.r[5]<<32),64)
                b=signed(self.r[6]|(self.r[7]<<32),64)
                target=((w&0x3ffffff)<<2)-self.base
                assert target in (394648,396380)
                ans=a*b if target==394648 else truncdiv(a,b)
                self.r[2]=ans&MASK;self.r[3]=(ans>>32)&MASK;pc+=8
            elif w&0xfc00003f==8:
                self.step(pc+4);break
            else:self.step(pc);pc+=4
        return signed(self.r[2]|(self.r[3]<<32),64)
def regression(jp,es,kis_pairs,base):
    regions=code_guard(jp,es);cases=0;transactions=0;dataset=[]
    scenarios=[(0,[0]*8,[0]*8),(1,[0]*8,[0]*8),(8,[1]*8,[0]*8),
       (0,[-1]*8,[0]*8),(2,[-2,3,0,1,-1,4,0,0],[1,2,0,3,0,0,1,0]),
       (50,[5]*8,[1]*8),(0,[0]*8,[10]*8),(99,[0]*8,[0]*8)]
    for name,j,k in kis_pairs:
        prices=check_kis(j,k);dataset.append({'resource':name,'records':len(prices),'min_price':min(prices),'max_price':max(prices),'metadata_bytes_per_record':70})
        for p in prices:
            for lv,m,b in scenarios:
                expected=truncdiv(p*(100+10*lv+3*sum(m)+2*sum(b)),100)
                assert CPU(es,base).price(p,lv,m,b)==expected,(name,p,lv,expected)
                cases+=1
    wallet=(2205<<16)+392
    for funds,price,spent in [(1,1,0),(84,84,0),(85,84,2),(1<<32,84,(1<<32)-1),(1<<40,(1<<32)+91,1<<32)]:
        c=CPU(es,base);c.write(wallet,8,funds);c.write(wallet+8,8,spent)
        c.r[17]=price&MASK;c.r[16]=price>>32
        c.linear(345232,345328)
        assert c.read(wallet,8)==funds-price and c.read(wallet+8,8)==spent+price
        credit=price//2;c.r[2]=credit&MASK;c.r[3]=credit>>32
        c.linear(348188,348232);c.step(348236)
        assert c.read(wallet,8)==funds-price+credit
        transactions+=2
    rejected=[]
    j,k=kis_pairs[0][1:]
    for o,name in [(0,'header'),(8+80,'price'),(8+100,'item_stat')]:
        bad=bytearray(k);bad[o]^=1
        try:check_kis(j,bad)
        except AssertionError:rejected.append(name)
        else:raise AssertionError('mutation was not rejected')
    bad=bytearray(es);bad[345252]^=1
    try:code_guard(jp,bad)
    except AssertionError:rejected.append('debit_instruction')
    else:raise AssertionError('mutation was not rejected')
    return {'native_sections':regions,'datasets':dataset,'synthetic_price_execution_cases':cases,
            'native_wallet_arithmetic_cases':transactions,'intentional_mutations_rejected':rejected,
            'runtime_shop_tested':False,'limitations':'Synthetic runtime item structs; helper arithmetic modeled; native instructions pinned; no full UI or RNG execution.'}
