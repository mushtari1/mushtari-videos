from make import *
g=lambda v: f"${v:,.0f}"
pts,d=chart('gold','GOLD','CYCLE','1986 se 2026: 40 saal, har cycle ka urooj aur zawaal',g,
 [('H',(1987,1),(1988,12)),('L',(1999,1),(2001,12)),('H',(2011,1),(2012,12)),('L',(2015,1),(2016,6)),('H',(2025,6),(2026,6),(-12,0,'right'))],
 [((2008,9),"2008\nMaali bohran",-2.5,2.1),((2020,3),"2020\nCOVID",-3.5,2.2),((2022,2),"2022\nRussia-Ukraine",-1.5,0.52),((2026,3),"Mar 2026\nUS-Iran jung",-5.2,0.62)],

 foot="Mahana average price (LBMA, datahub.io); Dec 2026: 21 Dec ka futures close (Yahoo Finance). Log scale.")
print(pts)
