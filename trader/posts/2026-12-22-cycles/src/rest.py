from make import *
import sys
w=sys.argv[1]
if w=='gold':
    exec(open('gold.py').read().split('\n',1)[1])
if w=='silver':
    print(chart('silver','SILVER','CYCLE','1986 se 2026: chandi sone se zyada tez bhaagti aur girti hai',lambda v: f"${v:,.1f}" if v<10 else f"${v:,.0f}",
     [('H',(1987,1),(1987,12),(12,4,'left')),('L',(1991,1),(1993,12)),('H',(2011,1),(2011,12)),('L',(2015,6),(2016,6)),('H',(2025,10),(2026,6),(-12,0,'right'))],
     [((2008,9),"2008\nMaali bohran",-2.8,2.3),((2020,3),"2020\nCOVID",-1.0,0.5),((2026,3),"Mar 2026\nUS-Iran jung",-5.2,0.55)],
     foot="Mahana average price (World Bank Pink Sheet); 2026: mahana futures close (Yahoo Finance). Log scale.")[0])
if w=='dxy':
    print(chart('dxy','DOLLAR','(DXY)','1986 se 2026: dollar ki taaqat ka 40 saala cycle',lambda v: f"{v:,.0f}",
     [('L',(1992,1),(1992,12)),('H',(2001,6),(2002,3)),('L',(2008,1),(2008,8)),('H',(2022,6),(2022,12)),('L',(2025,10),(2026,4))],
     [((1987,10),"1985 Plaza Accord\nke baad girawat",4.0,9),((2008,10),"2008\nMaali bohran",3.2,-6),((2020,3),"2020\nCOVID",-1.5,12),((2026,3),"Mar 2026\nUS-Iran jung",-4.5,-9)],
     log=False,ylim=(62,135),
     foot="Mahine ka aakhri close (ICE Dollar Index, Yahoo Finance). Is chart mein upar = dollar mazboot.")[0])
if w=='btc':
    print(chart('btc','BITCOIN','CYCLE','2016 se 2026: halving ke baad teizi, phir bari girawat',lambda v: f"${v/1000:,.0f}K" if v>=1000 else f"${v:,.0f}",
     [('L',(2016,1),(2016,6)),('H',(2017,10),(2018,1)),('L',(2018,10),(2019,2)),('H',(2021,9),(2021,12)),('L',(2022,9),(2022,12)),('H',(2025,6),(2025,11),(-12,0,'right'))],
     [((2020,3),"2020\nCOVID",0.9,0.33),((2022,11),"Nov 2022\nFTX dooba",1.6,0.33),((2026,3),"Mar 2026\nUS-Iran jung",0.2,0.33)],
     bottom='Har ~4 saal: halving → bari teizi → 70-80% girawat',start=(2016,1),halv=[((2016,7),"Halving Jul 2016",1300),((2020,5),"Halving May 2020"),((2024,4),"Halving Apr 2024")],
     foot="Mahine ka aakhri close (Yahoo Finance, BTC-USD); Dec 2026: 21 Dec tak. Log scale. Har cycle ~4 saal ka.")[0])
if w=='oil':
    print(chart('oil','CRUDE OIL','& JANG','1986 se 2026: jangein, bohran aur tel ki qeemat',lambda v: f"${v:,.0f}",
     [('L',(1998,6),(1999,2)),('H',(2008,5),(2008,8)),('L',(2015,10),(2016,4)),('H',(2022,3),(2022,7)),('L',(2025,10),(2026,1))],
     [((1986,4),"1986\nSaudi price war",1.6,0.62),((1990,10),"1990 Iraq-Kuwait\nGulf War",0.5,2.0),((2001,9),"9/11",-1.6,2.1),((2003,3),"2003\nIraq jung",0.6,3.0),((2009,2),"2008-09\nMaali bohran",2.4,0.62),((2022,3),"2022\nRussia-Ukraine",-4.5,1.3),
      ((2020,4),"Apr 2020 COVID\n(ek din -$37!)",-1.0,0.55),((2026,3),"Mar 2026\nUS-Iran jung",-0.6,0.3)],
     foot="Mahana average WTI (EIA, datahub.io); Dec 2026: 21 Dec ka futures close (Yahoo Finance). Log scale.")[0])
