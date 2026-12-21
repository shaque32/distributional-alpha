# release_dates.csv: release date per vintage with source URL, release page hash, zip hash, internal file dates. python3 -I scripts/release_dates.py
import zipfile, hashlib, re, csv, datetime as dt, sys, glob, os
sys.path.insert(0,'/home/user/wgt/wage/scripts')
import calendar_nyse as cal
W='/home/user/wgt/wage/'
V=[('N2002','oes02in4','Nov 2002','2003-11-19','History/ocwage_11192003.txt','OCCUPATIONAL EMPLOYMENT AND WAGES, 2002'),
('M2003','oesm03in4','May 2003','2004-04-30','History/ocwage_04302004.txt','OCCUPATIONAL EMPLOYMENT AND WAGES, MAY 2003'),
('N2003','oesn03in4','Nov 2003','2004-11-12','History/ocwage_11122004.txt','OCCUPATIONAL EMPLOYMENT AND WAGES, NOVEMBER 2003'),
('M2004','oesm04in4','May 2004','2005-05-26','History/ocwage_05262005.txt','OCCUPATIONAL EMPLOYMENT AND WAGES, MAY 2004'),
('N2004','oesn04in4','Nov 2004','2005-11-09','History/ocwage_11092005.txt','OCCUPATIONAL EMPLOYMENT AND WAGES, NOVEMBER 2004'),
('M2005','oesm05in4','May 2005','2006-05-24','History/ocwage_05242006.txt','OCCUPATIONAL EMPLOYMENT AND WAGES, MAY 2005'),
('M2006','oesm06in4','May 2006','2007-05-17','History/ocwage_05172007.txt','OCCUPATIONAL EMPLOYMENT AND WAGES, 2006 (listed on BLS archive as May 2006)'),
('M2007','oesm07in4','May 2007','2008-05-09','archives/ocwage_05092008.htm','Occupational Employment and Wages, May 2007'),
('M2008','oesm08in4','May 2008','2009-05-01','archives/ocwage_05012009.htm','Occupational Employment and Wages, May 2008'),
('M2009','oesm09in4','May 2009','2010-05-14','archives/ocwage_05142010.htm','Occupational Employment and Wages, May 2009'),
('M2010','oesm10in4','May 2010','2011-05-17','archives/ocwage_05172011.htm','Occupational Employment and Wages, May 2010'),
('M2011','oesm11in4','May 2011','2012-03-27','archives/ocwage_03272012.htm','Occupational Employment and Wages, May 2011'),
('M2012','oesm12in4','May 2012','2013-03-29','archives/ocwage_03292013.htm','Occupational Employment and Wages, May 2012'),
('M2013','oesm13in4','May 2013','2014-04-01','archives/ocwage_04012014.htm','Occupational Employment and Wages, May 2013'),
('M2014','oesm14in4','May 2014','2015-03-25','archives/ocwage_03252015.htm','Occupational Employment and Wages, May 2014'),
('M2015','oesm15in4','May 2015','2016-03-30','archives/ocwage_03302016.htm','Occupational Employment and Wages, May 2015'),
('M2016','oesm16in4','May 2016','2017-03-31','archives/ocwage_03312017.htm','Occupational Employment and Wages, May 2016'),
('M2017','oesm17in4','May 2017','2018-03-30','archives/ocwage_03302018.htm','Occupational Employment and Wages, May 2017'),
('M2018','oesm18in4','May 2018','2019-03-29','archives/ocwage_03292019.htm','Occupational Employment and Wages, May 2018'),
('M2019','oesm19in4','May 2019','2020-03-31','archives/ocwage_03312020.htm','Occupational Employment and Wages, May 2019'),
('M2020','oesm20in4','May 2020','2021-03-31','archives/ocwage_03312021.htm','Occupational Employment and Wages, May 2020'),
('M2021','oesm21in4','May 2021','2022-03-31','archives/ocwage_03312022.htm','Occupational Employment and Wages, May 2021'),
('M2022','oesm22in4','May 2022','2023-04-25','archives/ocwage_04252023.htm','Occupational Employment and Wages, May 2022')]
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
NAICS={'N2002':'2002','M2003':'2002','N2003':'2002','M2004':'2002','N2004':'2002','M2005':'2002','M2006':'2002','M2007':'2002'}
rows=[]
for v,z,ref,date,page,title in V:
    zp=W+'raw/%s.zip'%z; zf=zipfile.ZipFile(zp)
    nat4=[i for i in zf.infolist() if re.search(r'nat4d',i.filename,re.I) and 'owner' not in i.filename.lower()]
    mt=max(dt.datetime(*i.date_time).date() for i in nat4)
    pf=W+'raw/docs/nr/'+os.path.basename(page)
    txt=open(pf,errors='ignore').read() if os.path.exists(pf) else ''
    m=re.search(r'10:00\s*[AaPp]\.?[Mm]\.?\s*\(?(?:EDT|EST|ET)\)?',txt)
    d=dt.date.fromisoformat(date)
    sess=cal.is_session(d)
    rows.append(dict(vintage=v,reference_period=ref,release_date=date,release_time_et=(m.group(0) if m else 'not parsed'),
      release_url='https://www.bls.gov/news.release/'+page,release_page_title=title,release_page_sha256=sha(pf) if os.path.exists(pf) else '',release_page_http=200,
      weekday=d.strftime('%a'),nyse_session_on_release_date=sess,first_usable_session=cal.next_session(d).isoformat(),
      data_zip_url='https://www.bls.gov/oes/special-requests/%s.zip'%z,data_zip_sha256=sha(zp),data_zip_bytes=os.path.getsize(zp),
      newest_nat4d_member_date_in_zip=mt.isoformat(),
      member_date_minus_release_days=(mt-d).days,
      note=('archive copy contains nat4d member dated %d days after release: possible later revision of the archived file; release date still dated from news release'%(mt-d).days if (mt-d).days>30 else '')+('; release date is Good Friday (NYSE closed), first session next trading day' if not sess else '')))
w=csv.DictWriter(open(W+'release_dates.csv','w',newline=''),fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows: print(r['vintage'],r['release_date'],r['release_time_et'],r['nyse_session_on_release_date'],r['member_date_minus_release_days'])
