# Build tidy 4-digit all-occupation panel from work/csv/allocc_rows.csv. python3 -I scripts/build_panel.py
import pandas as pd, re, numpy as np
d=pd.read_csv('/home/user/wgt/wage/work/csv/allocc_rows.csv',dtype=str,keep_default_na=False)
VINT={ # zip: (vintage id, ref, release_date, naics_version)
'oes02in4':('N2002','Nov 2002','2003-11-19','NAICS2002'),
'oesm03in4':('M2003','May 2003','2004-04-30','NAICS2002'),
'oesn03in4':('N2003','Nov 2003','2004-11-12','NAICS2002'),
'oesm04in4':('M2004','May 2004','2005-05-26','NAICS2002'),
'oesn04in4':('N2004','Nov 2004','2005-11-09','NAICS2002'),
'oesm05in4':('M2005','May 2005','2006-05-24','NAICS2002'),
'oesm06in4':('M2006','May 2006','2007-05-17','NAICS2002'),
'oesm07in4':('M2007','May 2007','2008-05-09','NAICS2002'),
'oesm08in4':('M2008','May 2008','2009-05-01','NAICS2007'),
'oesm09in4':('M2009','May 2009','2010-05-14','NAICS2007'),
'oesm10in4':('M2010','May 2010','2011-05-17','NAICS2007'),
'oesm11in4':('M2011','May 2011','2012-03-27','NAICS2007'),
'oesm12in4':('M2012','May 2012','2013-03-29','NAICS2012'),
'oesm13in4':('M2013','May 2013','2014-04-01','NAICS2012'),
'oesm14in4':('M2014','May 2014','2015-03-25','NAICS2012'),
'oesm15in4':('M2015','May 2015','2016-03-30','NAICS2012'),
'oesm16in4':('M2016','May 2016','2017-03-31','NAICS2012'),
'oesm17in4':('M2017','May 2017','2018-03-30','NAICS2017'),
'oesm18in4':('M2018','May 2018','2019-03-29','NAICS2017'),
'oesm19in4':('M2019','May 2019','2020-03-31','NAICS2017'),
'oesm20in4':('M2020','May 2020','2021-03-31','NAICS2017'),
'oesm21in4':('M2021','May 2021','2022-03-31','NAICS2017'),
'oesm22in4':('M2022','May 2022','2023-04-25','NAICS2022')}
d['vintage']=d.zip.map(lambda z:VINT[z][0]); d['ref']=d.zip.map(lambda z:VINT[z][1]); d['release_date']=d.zip.map(lambda z:VINT[z][2]); d['naics_version']=d.zip.map(lambda z:VINT[z][3])
def kind(f):
    f=f.lower()
    if f.startswith('national'): return 'national_owner'
    lvl='nat4d' if 'nat4d' in f else 'nat3d'
    return lvl+('_owner' if 'owner' in f else '')
d['kind']=d.file.map(kind)
d.to_csv('/home/user/wgt/wage/work/csv/allocc_tagged.csv',index=False)
print(d.groupby(['vintage','kind']).size().unstack(fill_value=0))
