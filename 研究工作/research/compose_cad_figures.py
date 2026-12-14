from pathlib import Path
import sys,os
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'python_deps'));os.environ['MPLCONFIGDIR']=str(R/'mplconfig')
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager,FontProperties
fontManager.addfont('/System/Library/Fonts/STHeiti Medium.ttc');plt.rcParams.update({'font.family':[FontProperties(fname='/System/Library/Fonts/STHeiti Medium.ttc').get_name(),'DejaVu Sans'],'font.size':10,'svg.fonttype':'none','pdf.fonttype':42})
F=R/'figures'
def save(fig,name):
 for e in ['png','pdf','svg']:fig.savefig(F/(name+'.'+e),dpi=360,bbox_inches='tight',facecolor='white')
 plt.close(fig)
f,a=plt.subplots(figsize=(7.4,5));a.imshow(plt.imread(F/'cad_application.png'));a.axis('off');a.text(.03,.96,'桥梁壁面接触检测任务',transform=a.transAxes,fontsize=12,va='top',weight='bold')
a.annotate('无人机平台（概念）',xy=(.31,.48),xytext=(.02,.22),xycoords='axes fraction',textcoords='axes fraction',fontsize=10,arrowprops={'arrowstyle':'-','color':'#424d57'})
a.annotate('被动柔顺机械接口',xy=(.67,.56),xytext=(.55,.15),xycoords='axes fraction',textcoords='axes fraction',fontsize=10,arrowprops={'arrowstyle':'-','color':'#424d57'})
a.text(.59,.69,'接触反力',transform=a.transAxes,fontsize=9,color='#965717');a.text(.51,.30,'接近方向',transform=a.transAxes,fontsize=9,color='#17658c');save(f,'01_application')
f,axs=plt.subplots(1,2,figsize=(7.4,5.2));f.subplots_adjust(left=.01,right=.99,wspace=.03)
for ax,img,ttl in zip(axs,['cad_assembly.png','cad_exploded.png'],['(a) 总装配','(b) 分层爆炸示意']):ax.imshow(plt.imread(F/img));ax.axis('off');ax.set_title(ttl,fontsize=11,loc='left',pad=7)
# Full labels are in a compact keyed list, keeping the geometry unobscured.
f.text(.08,.06,'法向层：弹簧、导向、预紧与限位\n切向层：两组正交导向与对置弹簧\n倾转层：双轴保留关节、三点足环和检测头',fontsize=10,linespacing=1.6)
save(f,'02_cad_design')
# Same geometry, true hidden-line projections. Springs omitted in simplified views.
f,axs=plt.subplots(1,3,figsize=(7.4,3.6));f.subplots_adjust(wspace=.05)
for ax,v,ttl in zip(axs,['front','side','top'],['主视','侧视','俯视']):
 ax.imshow(plt.imread(R/'cad'/(v+'.png')));ax.axis('off');ax.set_title(ttl,fontsize=11)
f.text(.08,.07,'总装外廓约 Ø100 × 97 mm；法向增量行程12 mm；切向目标行程±3 mm。\n此图为设计核对用投影，弹簧采用简化表达；加工公差与极限位姿须另行审定。',fontsize=9,linespacing=1.5)
save(f,'08_orthographic')
