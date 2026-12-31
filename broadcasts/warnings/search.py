from pathlib import Path as P
import re,tarfile,csv,sys,collections,argparse,hashlib
parser=argparse.ArgumentParser(description='Count search leads in the controlled transcript archive. Results identify passages to check, not events.')
parser.add_argument('archive',type=P)
parser.add_argument('additional_dirs',type=P,nargs='*')
args=parser.parse_args()
ARCHIVE='83f9a034a2e63408a42ac5b97413d80eb6f4cd4ae7606f332c44696b09826ec1'
if hashlib.sha256(args.archive.read_bytes()).hexdigest()!=ARCHIVE:
    raise ValueError('Different timed-text archive')
def norm(t):
 t=t.translate(str.maketrans('يكئأإآؤة\u200c','یکیاااوه '))
 return re.sub('[^ء-ی0-9]+',' ',t)
def itertexts():
 with tarfile.open(args.archive,'r|gz') as f:
  for m in f:
   if m.isfile() and re.fullmatch('trx/[^./][^/]*/[^.][^/]+[.]txt',m.name):
    k=m.name.rsplit('/',1)[1][:-4]
    yield k,m.name.split('/')[1],f.extractfile(m).read().decode()
 for d in args.additional_dirs:
  for p in sorted(d.iterdir()):
   if p.is_file() and p.stat().st_size<600000:yield p.name,'other',p.read_text(errors='ignore')
patterns={
 'crowd':[r'تیرانداز.{0,96}(?:هدف|مردم|جمعیت|قابلیت)|مورد هدف قرار.{0,66}(?:جمعیت|قابلیت|وجود نداشت)|(?:امکان|قابلیت).{0,90}(?:زدن|هدف|شلیک).{0,32}جمعیت',r'نیرو|همکار|هدف|پلیس|تیرانداز|طرف|مردم'],
 'instruction':[r'(?:به ما|به نیرو|به پلیس|بهمون|نیروهامون|مامورا|به پرسنل|به همکاران).{0,60}(?:تاکید کرد|اعلام کرد|اجازه|ابلاغ|دستور|گفته شد|توصیه کرد|فرمان داد)|(?:ما دستور|گفتن به ما|به ما گفتن|دستور از|دستور داشت|ابلاغ کردیم|گفته شده بود)',r'پلیس|نیرو|مامور|فرمانده|فراجا|اغتشاش|اشوب|برخورد',r'تشخیص|تفکیک|میدان|تیر|گلوله|شلیک|اسلحه|سلاح|اغتشاش|مماشات'],
 'watch':[r'تماشا|کنج[کگ]|کنچ[کگ]|فضول|نظاره|تماشاگر',r'اطلاعیه|توصیه|بیانیه|والدین|مادران|خانواده|امنیتی|پلیس|انتظامی|اغتشاش|قاطع',r'والدین|مادران|خانواده|امنیتی|پلیس|انتظامی|قاطع|اطلاعیه|ماموران|بچه|فرزند'],
 'paper':[r'تخریب ?(?:گر|کر|گار|گرا|کار|کنند).{0,15}مسل|تهدید جدی تروریست|تفکیک لازم|شکست فج|دوم عملیاتش',r'خانواده|مرحله|منظور|نتانیاهو|نوجوان|خطرناک|بفرست|کشور شما|فرزند|ترامپ|تربیت|اموزش'],
 'separate':[r'تفکیک|تمیز بد|تمییز بد|تشخیص|جدا کن|جدا کردن|تمایز|تمیز داد|جدا کرد|تفاوتی بین',r'نمیشه|نمیشد|نمی شه|نمیکن|نمی شود|نمی تو|نتون|نتوان|سخت|دشوار|محال|ممکن نیست|امکان|غیر ممکن|ناممکن|وجود ندا|نمی شد|نمیتو',r'مامور|فرمانده|امنیت|فراجا|انتظامی|نیرو|پلیس|مسلح|اسلحه',r'جمعیت|مردم|معترض|تماشا|گناه|اغتشاش|عادی|اشوب|کشتن|فرزند|افراد'],
 'edit':[r'کشته های هدف|کشته ی هدف|کشته ها.*شکل می گیر|فاصله می گیرند و حافظان|عکس العمل.{0,23}نشان بدهیم',r'گروه|شروع|تروریست|امنیت|شلیک|مسلح|شلیک'],
}
patterns={k:list(map(re.compile,v)) for k,v in patterns.items()}
counts=collections.Counter()
seen=collections.Counter()
for key,method,body in itertexts():
    lines=re.findall(r'^\[(\d+:\d\d)\][ \t]*(\S.*)$',body,re.M)
    if not lines:continue
    seen[method]+=1
    text=''.join(norm(s)+' ' for _,s in lines)
    for label,pat in patterns.items():
        previous=-999
        for h in pat[0].finditer(text):
            j=h.start()
            if j-previous<160:continue
            context=text[max(0,j-335):j+min(len(h[0]),120)+335]
            if all(r.search(context) for r in pat[1:]):
                counts[method,label]+=1
                previous=j
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['transcript_set','files_with_timed_lines']+list(patterns))
# The archive digest fixes the two directory names and their lexical order.
fixed, variable = sorted(set(seen) - {'other'})
labels = {fixed: 'fixed_30s', variable: 'variable', 'other': 'other'}
for m,n in sorted(seen.items()):
    w.writerow([labels[m],n]+[counts[m,k] for k in patterns])
