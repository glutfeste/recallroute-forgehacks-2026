"""Compose a silent demo from actual browser QA screenshots, never mock UI."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, os, textwrap
root=Path(__file__).resolve().parents[1]
qa=root/'qa'
out=qa/'demo-scenes'
out.mkdir(exist_ok=True)
proof=json.loads((qa/'actual-ui-qa.json').read_text(encoding='utf-8'))
assert proof['metrics']==['80','90%','97%'] and proof['exported']==6 and proof['unknown'].lower()=='review'
assert proof['thirdManual']=='Edited by learner' and 'Contrast' in proof['after']
fontdir=Path(os.environ['WINDIR'])/'Fonts'
def font(name,size): return ImageFont.truetype(str(fontdir/name),size)
Fsmall=font('segoeuib.ttf',16); Ftitle=font('segoeuib.ttf',36); Fbody=font('segoeui.ttf',23); Fcaption=font('segoeui.ttf',16); Fbig=font('georgia.ttf',53)
bg='#f7f7f2'; ink='#183b2c'; green='#316a51'; dim='#587266'; line='#d5ded3'; white='#ffffff'
def text(draw,xy,s,f,color): draw.text(xy,s,font=f,fill=color)
def paragraph(draw,xy,s,width,f=Fbody,color=ink):
    x,y=xy
    words=s.split(); row=''
    for w in words:
        candidate=(row+' '+w).strip()
        if row and draw.textlength(candidate,font=f)>width:
            text(draw,(x,y),row,f,color); y+=33; row=w
        else: row=candidate
    if row: text(draw,(x,y),row,f,color); y+=33
    return y
def shot(name,box,img,at,size):
    sn=Image.open(qa/(name+'.png')).convert('RGB')
    if box: sn=sn.crop(box)
    sn.thumbnail(size,Image.Resampling.LANCZOS)
    x,y=at
    # Never fabricate UI; actual capture scaled/cropped, separate outside frame annotation.
    ImageDraw.Draw(img).rounded_rectangle((x-2,y-2,x+sn.width+2,y+sn.height+2),radius=6,fill=white,outline=line,width=2)
    img.paste(sn,(x,y))
    return sn.width,sn.height
slides=[
 ('01','A better question for every note','Start from a private, offline study workspace.','empty',(45,72,1332,945),'wide'),
 ('02','Paste notes or try a real example','Six original synthetic notes. Keep each idea on its own line.','notes',(64,462,1316,967),'wide'),
 ('03','Generate a learned recall deck','The actual model creates six prompts. It predicts Concept (63%) and Process (100%). The third note is misclassified as Evidence (74%).','cards',(637,470,1313,1029),'right'),
 ('04','Correct the model yourself','Choose Contrast for the comparison. The app identifies the manual edit and shows the unchanged source note when asked.','corrected',(650,355,1307,940),'right'),
 ('05','Do not confuse uncertainty with knowledge','The unfamiliar phrase gets Review (20%). The learner can choose their own study approach.','review',(650,500,1307,1018),'right'),
 ('06','An honest, reproducible experiment','80 synthetic training examples; 27/30 held-out labels correct (90%); 29/30 accepted (97% coverage). Contrast is weak: 3/6. No real-world accuracy claim.','model',(65,725,1314,922),'metric'),
 ('07','Your notes stay on your device','Responsive at 460px; the actual app exported all six cards as JSON, preserving the manual correction and original text. No account, API, or telemetry.','mobile',None,'mobile')
]
for num,title,body,name,crop,layout in slides:
    im=Image.new('RGB',(1280,720),bg); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1280,8),fill=green)
    text(d,(42,24),'RECALLROUTE  /  FORGEHACKS 2026',Fsmall,green)
    text(d,(1120,24),num+' / 07',Fsmall,green)
    text(d,(42,56),title,Ftitle,ink)
    d.line((42,108,1238,108),fill=line,width=2)
    if layout=='wide':
        paragraph(d,(42,121),body,1190,Fbody,dim)
        # For the large workflow, center the actual screenshot crop.
        boxmax=(1190,510)
        source=Image.open(qa/(name+'.png'))
        w,h=(crop[2]-crop[0],crop[3]-crop[1]) if crop else source.size
        scale=min(boxmax[0]/w,boxmax[1]/h); target=(int(w*scale),int(h*scale))
        shot(name,crop,im,((1280-target[0])//2,169),boxmax)
    if layout=='right':
        paragraph(d,(48,145),body,445,Fbody,ink)
        d.line((48,355,450,355),fill=line,width=2)
        text(d,(48,377),'LIVE APPLICATION CAPTURE',Fsmall,green)
        paragraph(d,(48,412),'English demo data only. All model predictions and actions come from the running app.',410,Fcaption,dim)
        boxmax=(700,530)
        w,h=crop[2]-crop[0],crop[3]-crop[1]; scale=min(boxmax[0]/w,boxmax[1]/h,1)
        shot(name,crop,im,(1280-42-int(w*scale),135),boxmax)
    if layout=='metric':
        paragraph(d,(48,142),body,1180,Fbody,ink)
        shot(name,crop,im,(43,300),(1190,230))
        d.rounded_rectangle((43,535,1237,630),radius=10,fill='#e6eee5')
        text(d,(68,553),'Model: multinomial Naive Bayes',Fbody,green)
        text(d,(68,588),'Words + bigrams • five intents • confidence abstention • local fit and inference',Fcaption,dim)
    if layout=='mobile':
        text(d,(48,155),'Private by design.',Fbig,green)
        paragraph(d,(48,235),body,665,Fbody,ink)
        d.line((48,412,700,412),fill=line,width=2)
        text(d,(48,437),'Reproduce the model and UI from the source.',Fbody,green)
        paragraph(d,(48,487),'A small working prototype with transparent limits.',660,Fcaption,dim)
        shot(name,crop,im,(920,128),(295,540))
    d.line((42,681,1238,681),fill=line,width=1)
    text(d,(42,690),'ACTUAL BROWSER OUTPUT  /  ORIGINAL RECALLROUTE PROTOTYPE',Fcaption,dim)
    text(d,(1118,690),'8 SEC / SCENE',Fcaption,dim)
    im.save(out/(num+'.png'),optimize=True)
concat=''.join("file '"+(out/(num+'.png')).as_posix()+"'\nduration 8\n" for num,*_ in slides)
concat+="file '"+(out/'07.png').as_posix()+"'\n"
(out/'slides.txt').write_text(concat,encoding='utf-8')
print(f'{len(slides)} actual screenshot scenes, 56s target; {out}')
