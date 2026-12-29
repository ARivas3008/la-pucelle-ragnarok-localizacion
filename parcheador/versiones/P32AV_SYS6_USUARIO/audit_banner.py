"""Measure the user's screenshot, without inferring a universal Y fix.
Usage: python audit_banner.py image.webp QA_SYS6.json
"""
from PIL import Image
import numpy as np
import json,sys
from pathlib import Path
im=np.asarray(Image.open(sys.argv[1]).convert('RGB'))
assert im.shape==(691,1536,3)
grey=im.min(2);white=grey>150
rows=[y for y in range(295,420) if white[y,200:1340].sum()>300]
assert len(rows)==6 and rows[3]-rows[2]>30
mid=(sum(rows[:3])/3+sum(rows[3:])/3)/2
def bbox(x1,x2):
 y,x=np.where(grey[314:398,x1:x2]>140)
 return [int(x.min()+x1),int(y.min()+314),int(x.max()+x1),int(y.max()+314)]
p=Path(sys.argv[2]);q=json.loads(p.read_text())
q['banner_screenshot']={'frame_lines_y':rows,'frame_middle_y':mid,'ink_bbox_rgb_min_gt_140':bbox(600,945),'body_bbox_excluding_open_exclamation':bbox(634,945),'method':'screenshot luminance threshold; CRT and antialias affect margin; one screenshot only, not runtime correction','p32au_has_global_y_center':False}
p.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
