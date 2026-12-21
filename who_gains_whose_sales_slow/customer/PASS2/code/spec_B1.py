from fw import *
# ---- PIER 1: segment note gives domestic / Canada / royalty shares of net sales
for a in byc['278130']:
    pat=r"domestic operations provided ([\d.]+)%, ([\d.]+)% and ([\d.]+)% of its net sales, with ([\d.]+)%, ([\d.]+)% and ([\d.]+)% provided by stores in Canada, and the remainder from royalties"
    v=nums('278130',a,pat)
    assert v,a
    dom,can=v[0]/100,v[3]/100
    R('278130',a,'accept','',a=round(dom,3),b=1.0,c=round(dom+can,3),
      flags='b_descriptive_single_category;a_domestic_share_of_net_sales_disclosed;c_royalties_excluded',
      q=[r"domestic operations provided [\d.]+%, [\d.]+% and [\d.]+% of its net sales, with [\d.]+%, [\d.]+% and [\d.]+% provided by stores in Canada, and the remainder from royalties[^.]{0,60}",r'is a specialty retailer that offers a broad range of products in its stores'],
      note='first pass indeterminate on Canadian stores; segment note discloses domestic/Canada/royalty shares of net sales')
