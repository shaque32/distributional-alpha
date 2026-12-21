import sys; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from screenlist import *; from proceed_list import *
OV={}  # cik -> (reason, custom regex or None)
def setr(ciks,reason,rx=None):
    for c in ciks: OV[c]=(reason,rx)
# cruise
setr([815097,884887,1318742,1513761,1534814],'NOT_IN_DICT',r'(guests|passengers)[^.]{0,200}(percent|%|North America|United States)')
# airlines
setr([4515,6201,27904,100517,701345,92380,766421,948846,1158463,1172222,1362468,1498710,1614436],'INDETERMINATE',r'(passenger|international|leisure|business travel)[^.]{0,160}(percent|%)')
setr([793733,1159154,914397,1166291],'NOT_CONSUMER',r'(capacity purchase|code.?share|United|Delta|American|US Airways|fixed.fee)[^.]{0,200}')
# restaurants/food service rejects
setr([7032,1584509],'NOT_CONSUMER',r'(business|institutions|healthcare|education)[^.]{0,200}')
setr([49754,1041061,63908,1352801,1547282,1357204,1041379,1636222,901491,1592379,69733,1100270],'FRANCHISOR',r'franchis[^.]{0,200}(percent|%)|(percent|%)[^.]{0,120}franchis')
setr([813920,943823,1525769],'MULTI',r'(amusement|games|entertainment)[^.]{0,200}(percent|%|revenue)')
setr([829224,1673358],'NONUS',r'(United States|international|outside)[^.]{0,200}(percent|%)')
setr([935419],'MULTI',r'(alcoholic|service revenue|nightclub)[^.]{0,200}')
setr([906780],'NOT_IN_DICT',r'(gaming|casino|racetrack)[^.]{0,200}')
setr([1399520,1585583],'INDETERMINATE',r'(blank check|business combination|acquisition)[^.]{0,200}')
# retail rejects
setr([1314592],'MULTI',r'Tea, tea-related merchandise')
setr([1360530],'INDETERMINATE',r'(vitamins|sports nutrition|supplements)[^.]{0,200}(percent|%)')
setr([1502034],'FRANCHISOR',r'(franchis|wholesale|manufactur)[^.]{0,200}(percent|%|revenue)')
setr([1019849],'NONUS',r'(United Kingdom|U\.K\.|international)[^.]{0,200}(percent|%|revenue)')
setr([1012019,900075,1395942],'NOT_CONSUMER',None)
setr([912833,1057060,1669779],'NOT_IN_DICT',None)
setr([1361709,1378453,1562039],'NOT_CONSUMER',r'(wholesale|fleet|trucking|dealer)[^.]{0,200}')
setr([898173,1158449,77449,1378950],'NOT_CONSUMER',r'(professional|commercial|DIY|do-it-yourself|wholesale)[^.]{0,200}')
setr([1563407],'NOT_CONSUMER',r'(business customers|foodservice|household and business)[^.]{0,200}')
setr([84129,104207,64803,1618921],'THIRD_PARTY',r'third[- ]party[^.]{0,200}(percent|%)|(percent|%)[^.]{0,200}third[- ]party')
setr([353230,1388195,885721,1532063,1170650,1610092],'NOT_CONSUMER',r'(customers|members|plan sponsors|facilities|long-term care)[^.]{0,200}')
setr([17485],'THIRD_PARTY',r'(Medicare|third.party|insurance)[^.]{0,200}(percent|%)')
setr([1080029],'INDETERMINATE',None)
# telecom / cable
setr([1377013,1091667,1271833,1053112,1064116,1161364,1096788,1289785,1571833,1701051,1702780,1611983,1632127,1166691],'MULTI',r'(video|high-speed data|voice|residential)[^.]{0,200}(percent|%)')
setr([732712,732717,101830,1283699,821130,1051512,18926,20520,68622,1037949,1282266,716133,943117,71557,75679,808461,1304421,766561,1062613,1089511,1487986,1288359,354963,1520744,1328571,879585,1126216,1130888],'INDETERMINATE',r'(residential|consumer|retail)[^.]{0,200}(percent|%)')

GEN=[916457,1126294,1135361,1172136,1296445,1419242,1561660,1567683,1637757,1599947,1620702,1603145,1379714,1383650,1499200,3570,1376986,1637880,1044435,1388686,1368265,1445049,1013871,1004440,1320729,1081316,1396633,1606268,1528356]
setr(GEN,'NOT_CONSUMER',r'(wholesale|power purchase|contracted|customers)[^.]{0,200}')
setr([1396633],'INDETERMINATE',r'(retail electric|shell|no revenue|development)[^.]{0,200}')
setr([1606268,1528356,1023291],'MULTI',r'(residential|commercial|electricity|natural gas)[^.]{0,200}(percent|%)')
setr([92103,827052],'RESID_LT70',r'40\.2% residential')
setr([1410636],'RESID_LT70',r'residential customers accounted for 91\.1%')
setr([78128],'RESID_LT70',r'Residential water')
