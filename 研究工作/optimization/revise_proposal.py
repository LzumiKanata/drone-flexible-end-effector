from pathlib import Path
import zipfile,copy,json,hashlib,sys
from lxml import etree as E
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,'/Users/projectuser/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents/scripts')
from docx_ooxml_patch import _qn
SOURCE=Path('/Users/projectuser/Desktop/outputs/国家级大创_无人机桥梁壁面被动柔顺末端机构申报书.docx')
DEST=ROOT.parent.parent/'outputs/国家级大创申报书_原创性强化优化稿.docx'
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
P={
43:'图1-1给出无人机、柔顺机构、检测头和壁面的物理接触链，并标出反力及接近方向。机体位姿和接近速度作为外部输入，接触力、位移与姿态用于描述状态；弹簧、横向约束、阻尼、预紧和限位通过模型与测量对应。',
46:'物理接触链与测量输入示意，真实参数在检测头和平台确定后填写。',
48:'图 1-2  接触坐标与几何误差定义',
49:'法向、切向、间隙与压入量采用统一约定；接触力窗口由检测头要求确定。',
50:'图1-2定义法向偏差、切向偏差及姿态误差。过高的刚度可能放大接触力变化，过低的支撑又可能增加漂移。因此分别约束法向行程、横向位移、倾转和复位；接触力窗口由真实检测头给定，预紧、阻尼与限位通过标定和试验确定。',
4:'概念结构与任务关系示意',
13:'本项目面向无人机桥梁壁面接触检测中的机械适应问题，研究定位与姿态误差如何经末端结构转化为冲击、力波动和横向漂移。已有研究已采用弹性缓冲、柔顺球铰和被动对准，本项目在此基础上，考察平行法向弹簧、独立横向约束及有限转角关节的参数配置，寻找满足检测力窗口和误差容限的可实施方案。',
14:'项目拟以三组平行压缩弹簧、可更换横向约束单元、有限转角球铰、阻尼与机械限位构成基线；建立具有统一坐标、量纲和接触边界的刚度及动力学模型；制作刚性、单轴弹性和复合柔顺三类末端。通过同检测头、同界面和同加载指令的对照，结合横向约束替换、阻尼旁路和球铰锁止试验，区分结构配置与控制输入对响应的影响。',
15:'预期贡献为特定接口约束下的结构实现、预紧—阻尼—限位匹配规律和接触成功工况图。三项贡献均以查新、参数辨识和重复实验为成立条件。项目以台架本体验证为主，具备平台条件后再开展飞行集成；形成可追溯的模型、样机、原始数据与适用边界。',
17:'项目定位为桥梁检测机械接口的参数设计与验证。立项依据是具体任务仍需匹配机构刚度、允许行程与接触窗口，而非被动柔顺原理尚未出现。研究将已有机械方法作为比较基线，把差异落实到可更换约束单元、实际接口尺寸和误差工况。',
35:'正文区分已有原理、本项目拟开展的工作与现有预研文件。性能考核值属于阶段目标；公平对照结果在模型复算与台架实验完成后填写。',
59:'本项目拟研究的增量是给定平台、检测头及误差条件下的参数规律与实物验证。采用弹簧、球铰、阻尼及多指标评价均有已有研究基础；结构组合是否产生新的有效工作域，需要与近似方案对照并经查新确认。',
64:'已有研究已开展无人机接触式基础设施检测。González-deSantos等研究碰撞缓解载荷与接近过程反弹[1]；Sanchez-Cuevas等将轻量机械臂、柔顺关节和测力用于接触检测[2]；Bodie等利用全向平台实现接触力与力矩作用[3]。本项目沿用接触任务背景，集中研究末端机构的参数匹配。',
65:'Mohammadi等已在欠驱动四旋翼的被动工具中采用柔顺球铰和弹性吸能装置，并考虑摩擦约束与接触保持[4]；Ivanovic等研究了空中机械臂的桥梁传感器安装[9]。因此“被动末端降低控制负担”“球铰加缓冲实现接触”属于已知思路，不能单独作为本项目的原创结论。',
66:'Hui等针对全驱动空中机器人提出被动对准的控制策略，给出摩擦和转动条件并进行实验[21]。该工作说明对准与滑移约束已有联合分析。本项目主要改变机械接口及参数验证方式，比较时需明确其与控制策略、平台驱动形式的差别，避免把不同平台的性能直接比较。',
68:'被动柔顺可由弹性元件、柔性铰链、浮动平台及关节实现。RCC、多点接触、弹性支撑和限位均为已有结构方法[5,6,18]。本项目以这些方法为基础，选择平行弹簧作为法向载荷路径，并通过可替换导向或柔性叶片调整横向约束；是否形成可用的方向性刚度由整机测量检验。',
69:'候选比较关注相同载荷、空间及检测头条件下的实际可实现性。球铰允许有限倾转并不自动产生可靠复位；导向或叶片也可能引入法向附加刚度与摩擦。设计时分别识别各单元的刚度、回差和耗能，再评估整体耦合，不预先假定各路径完全解耦。',
72:'等效质量—弹簧—阻尼、接触雅可比、摩擦锥及Hunt–Crossley接触模型均作为已有分析工具使用[4,7,8,22]。项目新增工作是识别本机构的参数、明确模型误差，并检验模型对不同预紧、阻尼和限位设置的预测能力。',
77:'2026年12月5日复核CN117657488B与JP7844070B1的公开权利要求，并核对RCC原理来源；其余专利保留为检索线索。表中结构比较不构成自由实施结论。',
78:'CN117657488B的权利要求1、5等涉及含舵机和双同轴压缩弹簧的弹性关节及相应控制；JP7844070B1权利要求1要求至少三个等角布置、轴线向检测点汇交的弹性支撑及壁面侧接触点。平行弹簧与独立横向约束是本基线可识别的结构差别，但差别本身尚不足以证明新颖性或创造性。',
80:'现有工作已经覆盖弹性缓冲、姿态适应与接触保持。本项目把问题收窄为三个可检验问题：在固定接口和质量约束下，横向约束单元能否调整刚度比且不明显损失法向行程；预紧、阻尼与限位如何共同改变冲击和复位；上述配置在非零姿态误差和偏心工况下能否扩大成功接触范围。',
81:'拟形成的增量分别为可替换约束单元的结构与标定结果、具有适用范围的参数匹配规律、采用配对及消融试验获得的工况图。申报阶段将其列为研究假设。若与已有方案等价，则保留工程实现与实验结果，调整原创性主张。',
83:'研究现状表明，本课题具备明确的已有技术基础。申报价值应由任务约束、可执行的参数研究和可重复实验支撑。后续将“结构名称”转化为具体设计变量，将“稳定接触”转化为统一窗口和失败判据，并逐项比较已有方案。',
88:'在给定无人机载荷接口、检测头工作窗口及允许误差范围内，设计一套可标定的被动柔顺末端；研究法向弹性、横向约束、倾转、预紧及限位的耦合，建立参数与成功接触工况的对应关系，以同条件对照和消融实验检验其有效性。',
92:'提出平行法向弹簧与可更换横向约束单元协同的基线，完成接口、连接、运动范围和限位设计。',
100:'围绕平行法向弹簧、横向导向或叶片、有限转角球铰和机械限位形成基线。将三斜撑RCC保留为候选参考，避免在基线描述中混用两种结构。先闭合各零件连接与运动约束，再比较更换单元前后的整机刚度与回差。',
104:'建立静力、模态及接触模型，记录材料、边界和接触参数的来源。先统一检测头、壁面、质量和驱动指令，再扫描机构刚度、预紧、阻尼与限位。将偏心和姿态误差作为独立输入，输出性能与失败边界；采用台架数据检验模型误差。',
106:'三类末端采用相同检测头、接触材料、安装位置和驱动指令，在标准平面上完成核心对照，再扩展偏心、粗糙度和曲率工况。增设横向约束替换、阻尼旁路和球铰锁止的消融，检验各单元作用。出现限位、卡滞、失联或传感器饱和时保留为失败记录。',
108:'关键问题是方向性刚度的可调性和约束耦合。横向约束增强可能同时改变法向刚度、摩擦和回差；球铰姿态适应可能引起偏载与接触力矩；提高预紧会占用有效行程。项目通过整机刚度矩阵、接触工况图及拆换单元试验确定适用区间。',
111:'左图为已有三斜撑线性平移子模型，右图为本基线待标定目标；图中数值均非实验结果。',
112:'在所示简化模型中，α增大时k_n下降、k_t上升，不能据此推导“大角度导致法向过硬”。该关系未包含承载、转角耦合、预紧及行程限制。本项目采用平行弹簧与独立横向约束，以便分别更换单元；是否能够独立调参须用整机标定结果判断。',
114:'研究假设一：在接口、弹簧和检测头保持一致时，更换横向导向或叶片参数，可以改变横向/法向刚度比，且法向行程仍满足任务要求。检验依据为多方向静载标定、归一化耦合指标和约束单元替换实验。',
115:'研究假设二：在统一接触界面和驱动指令下，预紧、阻尼与限位的匹配存在可用参数区间，使峰值、稳态力和复位同时满足约束。检验依据为参数扫描、触限记录和重复台架试验，输出成立与失效的条件。',
116:'研究假设三：在非零姿态误差及偏心条件下，上述配置能相对单轴弹性基线扩大成功接触工况范围。采用三类末端配对对照及球铰锁止等消融，报告每个工况的成功率和置信区间；评价程序本身作为验证方法使用。',
117:'三项假设均可能被实验否定。拟主张的原创增量限定为经查新确认的具体结构差异、经实验支持的参数规律及工况图；常规元件、通用方程和已有评价指标按来源引用。',
120:'项目以机械接口为主线，飞控与检测算法作为外部条件。先完成可检查的台架成果，条件具备后开展飞行适配。对检测头参数、平台型号和团队设备等未落实信息继续保留填写位置。',
133:'任务与接口关系示意；检测头与平台型号确定后补充真实安装和载荷参数。',
138:'基线采用平行压缩弹簧、可替换横向约束、有限转角球铰及机械限位。它与汇交式RCC和舵机弹性关节在几何及驱动形式上有差别；球铰、弹簧与阻尼组合本身已有公开研究[4]。项目将以连接细节、标定结果和同条件对照说明增量。',
139:'图4-3展示单轴弹性、三斜撑和复合柔顺候选的概念几何，供比较载荷路径。此处A/B/C是构型图标签；后文性能对照统一使用R刚性、S单轴弹性、H复合柔顺，避免将RCC候选误作为刚性对照。',
144:'概念基线包含上承载板、平行弹簧、横向约束、浮台、有限转角关节和检测头。现有CAD可表达组件形状与相对位置；下一步需闭合叶片端部连接、阻尼传力、球铰保持与限位运动。零件几何存在不等于相应刚度和载荷路径已实现。',
151:'基线变量为单簧刚度k_s、横向约束参数、预紧量x_0、有效行程δ_m、允许角θ_m、阻尼c、导向间隙e和检测头质量m_p。支撑角α仅用于三斜撑候选比较；基线的平行弹簧取α=0。质量和尺寸上限由真实平台确定。',
153:'接触坐标系采用C={t,b,n}，n指向壁面内部，t、b位于切平面。浮台相对上接口的小位移为q=[uᵀ,θᵀ]ᵀ，分量顺序统一为t、b、n。r_i取浮台参考点到支撑作用点的矢量，s_i为支撑轴线单位矢量，则轴向伸缩为：',
155:'三斜撑候选中s_i=[sinαcosφ_i,sinαsinφ_i,cosα]ᵀ；平行基线取s_i=[0,0,1]ᵀ。令T_i=[I,−S(r_i)]，由弹性能二次型把单簧刚度映射到浮台。线性模型忽略的预紧几何刚度、间隙与摩擦由后续辨识补充。',
158:'K_g为导向或叶片的刚度，K_h为关节及头部连接的结构刚度；接触界面另在动力学中建模，避免重复计入。为比较平移与转角耦合，取固定参考长度L_c，令q=Dq̃，D=diag(I₃,I₃/L_c)，并使用K̃=DᵀK_CD。',
160:'ρ_θ经L_c²归一化后与ρ_k均为无量纲量；ρ_c在同一参考点、坐标系及L_c下比较。三斜撑公式仅用于线性平移子模型，整体自由度、预紧和接触位置变化后，需重新构造刚度矩阵并检查失稳与行程。',
162:'定义间隙g=n_wᵀ[p_w−p_H(q)]，其中n_w朝向壁面内部；接触前g>0。罚模型压入量δ=max(0,−g)，允许微小几何压入以近似真实变形，不能同时把g≥0作为严格约束强制求解。法向反力方向为−n_w，幅值采用Hunt–Crossley型模型[22]：',
165:'k_c单位为N/mᵖ，d_c单位为N·s/mᵖ⁺¹；p=1时分别为N/m和N·s/m²。参数由同一材料、速度区间的冲击试验辨识。切向速度相对壁面定义，滑动摩擦反向于该速度。F_c与力矩按同一坐标映射；预紧、限位和导向摩擦作为结构项显式记录。',
167:'F_b为机体侧等效输入。作单模态近似时，选定位移形状向量Φ并写q≈Φx，x是选定方向的结构位移；Φ须满足连接约束且说明归一化。通过虚功投影得到等效参数，接触雅可比J_c仍用于力映射，不将它直接当作位移模态：',
170:'Q_x=Φᵀ(J_cᵀF_c+F_b)，其符号由前述坐标决定。x为结构位移，δ为界面压入量，两者通过几何关系连接。单模态模型仅适用于小位移、弱耦合工况；偏心或转角较大时保留多自由度模型。',
173:'图 4-6  接触模型与同条件对照流程',
174:'流程图表示拟实施的复算与验证；当前没有以公平对照确认的性能曲线。',
175:'表 4-2  法向同条件仿真的初选设置',
176:'共同设置：m=0.80 kg、v₀=0.12 m/s、保持压入指令2 mm；k_c=30000 N/m、d_c=55 N·s/m²、p=1，均为演示假设。原预研组改变了接触参数及加载量，结果不用于证明结构优越；本表待复算，实物阶段按标定值替换。',
178:'采用固定行程δ_m归一化速度相关长度，采用L_c归一化转角刚度。无量纲参数用于组织扫描与试验，不能单独证明稳定性；成功接触还需满足峰值、工作力窗口、行程、倾转、滑移及复位要求。',
182:'线性刚度在小位移区使用，模型角域与完整试验角域分别报告。Hunt–Crossley参数仅用于标定的材料和速度区间。S_f仅在F_n大于接触判定阈值时计算；接触丢失另记失败，不能用接近零的法向力作分母。',
184:'图 4-7  五阶段接触过程与测量判据',
185:'阶段示意按预先冻结的阈值与时间戳判定，不代表动力学求解所得姿态轨迹。',
187:'按连接与干涉、静载、模态、接触响应的顺序建模。公平对照固定质量、检测头、壁面材料与驱动轨迹，再改变机构参数；对质量无法完全一致的样机，同时报告配重对照和实际质量。参数扫描加入非零角度与偏心，并保存失败工况及求解收敛记录。',
190:'台架采用R刚性、S单轴弹性、H复合柔顺三组。核心矩阵为3级速度×3级角度×3组×每工况10次，共270次，顺序随机并按壁面/日期配对。速度和角度数值由量程与行程预试冻结。扩展偏心与粗糙度，并在代表工况开展约束替换、阻尼旁路及球铰锁止消融。',
192:'图 4-8  台架及基线与消融对照设计',
195:'关键及失效边界工况追加不少于30次试验，逐工况报告二项成功率置信区间，不以所有工况合并比例替代单工况结论。预试后冻结工况、排除规则和重复次数。',
197:'记录原始力、位移、姿态与统一时间戳。滤波器与容差带在比较前固定，各组保持一致。峰值同时报告原始值和滤波值；稳定时间以检测头目标力窗口为参照，需连续保持指定时间。无接触、饱和或超过观测窗的样本按预设规则处理并单独计数。',
199:'优化输出为具有适用范围的参数集合和接触成功工况图。比较预先指定的主要指标，给出组间差值、区间及样本量；通过消融解释增量来源。模型参数拟合与验证采用分开的工况，避免用同一组数据同时标定和证明预测准确。',
207:'名义手算：三簧各500 N/m，则k_n≈1500 N/m；取k_t=1800 N/m，ρ_k=1.2。以m_eq=0.80 kg、c_eq=35 N·s/m计，ω_n≈43.3 rad/s、ζ≈0.505，二阶线性近似t_s≈0.18 s。该估计不包含界面及驱动变化，不能作为真实稳定时间或传感器量程的唯一依据。',
209:'样机模块包括上接口、弹簧、横向约束、球铰、浮台、探头及限位。平行基线通过更换弹簧和约束单元开展参数对照；三斜撑候选单独建模。详细设计重点补齐叶片端部夹持、阻尼传力、球铰保持与防松连接，并检查可复位的实际运动范围。',
225:'当前前期基础为申报论证稿、参数化CAD与图源、接触模型脚本、示例数据及实验字段建议。已对关键文献和两项近似专利进行公开文本对照。现有成果处于方案与预研阶段，尚未形成样机、标定或台架数据。',
226:'参数脚本、STEP模型和图件可作为工程实现的来源记录，但不能单凭这些文件证明结构原理为本团队首创。后续保存设计日志、版本记录和成员分工，将已有方法、独立实现、修改及实验发现分别记录；数据表模板与真正原始测量文件分别归档。',
239:'验收材料包括可复现的结构参数和模型、三类末端及消融配置、分工况原始数据、误差与失败分析、参数规律和适用范围。研究计划与已经取得的结果分栏记录，每一项性能结论附条件、对照、样本量和不确定度。',
250:'本项目的差异化重点是特定接口下的可替换约束实现、预紧—阻尼—限位匹配规律及可复核工况图。结构和方法的新颖性由查新支持，性能由同条件数据支持；若仅完成已有方案的独立实现，则按工程实现和学习成果表述。',
256:'样机预算优先保障可更换弹簧、横向约束和可调限位。测量与标定费用用于获得可信数据；标准接触头控制形状、质量与材料。检测头未定时先验证通用机械接口，确认任务窗口后再进行专用适配。',
277:'若多个独立工况重复出现同一失效且参数修正无效，则评审构型回退。严重过载、失稳或紧固失效可直接触发停试与回退，不等待累计次数。所有失败与修改均保留，使结题能够说明设计演进依据。',
282:'在方案冻结前形成近似论文和专利的特征对照表，覆盖结构、连接、轴线、驱动、接触点及参数方法。对专利按权利要求要素比对；论文新颖性和自由实施分别判断。拟公开或申请成果时再按学校要求审查来源与贡献。',
293:'项目先评估标准壁面与限定误差范围内的可用性。完成样机和任务专用检测头验证后，再讨论向桥梁现场推广；对隧道、擦拭或传感器安装等扩展任务，需重新确认载荷、界面和环境条件。',
320:'文献作为原理与近似方案依据；直接支撑创新边界的来源见正文[1–4,16–18,21,22]。提交前按学校格式统一著录，并继续补充最接近方案的全文、版本及特征对照。',
}

with zipfile.ZipFile(SOURCE) as z:parts={n:z.read(n) for n in z.namelist()}
doc=E.fromstring(parts['word/document.xml']);body=doc.find('w:body',NS);ps=body.findall('w:p',NS);tables=body.findall('w:tbl',NS)
changes=[]
def text(e):return ''.join(e.itertext())
def plain(p,s):
    rp=next(iter(p.findall('w:r/w:rPr',NS)),None)
    rp=copy.deepcopy(rp) if rp is not None else None
    for ch in list(p):
        if ch.tag!=_qn('w','pPr'):p.remove(ch)
    r=E.SubElement(p,_qn('w','r'))
    if rp is not None:r.append(rp)
    t=E.SubElement(r,_qn('w','t'));t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=s
for i,s in P.items():
    old=''.join(ps[i].xpath('.//w:t/text()',namespaces=NS));plain(ps[i],s);changes.append({'paragraph':i,'before':old,'after':s})
def cell(ti,ri,ci,s):
    tc=tables[ti].findall('w:tr',NS)[ri].findall('w:tc',NS)[ci]
    pp=tc.findall('w:p',NS);plain(pp[0],s)
    for p in pp[1:]:tc.remove(p)
    changes.append({'table':ti,'row':ri,'col':ci,'after':s})
# Literature comparison includes the closest passive-tool work.
for r,vals in enumerate([
 ['弹性接触载荷','González-deSantos等[1]','碰撞缓解与接触保持已有研究','本项目需补具体参数及工况验证'],
 ['柔顺球铰与吸能','Mohammadi等[4]','球铰＋吸能用于无人机已公开','具体接口和可替换约束待检验'],
 ['被动对准','Hui等[21]','摩擦与转动条件已有分析','机械调参与控制策略分别比较'],
 ['RCC与汇交支撑','US4848757A、JP7844070B1','方向性柔顺与壁面支撑已有方案','平行轴线差别尚需查新'],
 ['接触动力学','Hogan[8]、Hunt–Crossley[22]','通用模型作为已有工具引用','参数辨识与预测误差为拟研究工作']
],1):
 for j,s in enumerate(vals):cell(2,r,j,s)
cell(3,1,4,'已核对公开权利要求，未作自由实施结论')
cell(3,2,4,'已核对独立及相关从属要素，完整比对待完成')
cell(3,4,4,'系统级检索线索，待全文与要素核查')
cell(3,5,4,'系统级检索线索，待全文与要素核查')
cell(4,6,1,'待试验');cell(4,6,2,'待标定');cell(4,6,5,'拟研究基线')
# Correct dimensions and reduction definitions.
cell(7,0,0,'K_C = Σ_i T_iᵀ(k_i s_i s_iᵀ)T_i + K_g + K_h')
cell(8,0,0,'ρ_k = k_t/k_n；ρ_θ = k_θ/(k_n L_c²)；ρ_c = ‖K̃−diag(K̃)‖_F / ‖K̃‖_F')
cell(12,0,0,'m_eq = ΦᵀMΦ；c_eq = ΦᵀCΦ；k_eq = ΦᵀK_CΦ')
cell(13,0,0,'m_eq ẍ + c_eq ẋ + k_eq x = Q_x(t)')
cell(16,0,0,'Π_v = v₀√(m_eq/k_n)/δ_m；Π_F = F₀/(k_nδ_m)；Π_k = k_t/k_n')
cell(23,0,0,'δ_req = x₀ + δ_dyn + δ_error + δ_tolerance ≤ δ_limit')
rows=[['组别','k_n N/m','c_n N·s/m','界面参数','驱动设置','待验证输出'],['R 刚性','120000','7','三组一致','三组一致','峰值与接触保持'],['S 单轴弹性','1500','18','三组一致','三组一致','稳定时间与行程'],['H 复合柔顺','1500','35','三组一致','三组一致','法向演示＋多自由度验证']]
for r,vs in enumerate(rows):
 for j,s in enumerate(vs):cell(15,r,j,s)
cell(18,1,1,'速度引起的特征位移与可用行程之比')
cell(18,1,2,'按预试确定扫描范围')
cell(25,2,3,'预研等效质量假设，未以称重或模态确认')
cell(25,6,3,'阻尼设计目标，型号与实测待确认')
cell(25,8,1,'k_c: N/mᵖ；d_c: N·s/mᵖ⁺¹')
cell(21,4,1,'进入目标力窗口并持续保持预设时间；未稳定单列')
cell(30,4,3,'同界面、同指令、质量匹配；报告差值区间')
cell(30,5,3,'同界面、同指令重复对照；报告差值区间')
cell(30,6,3,'基线未稳定时报告未收敛，不计算确定降幅')
cell(30,10,3,'逐工况样本量和二项置信区间一并报告')
cell(31,1,0,'方向性刚度调参与耦合');cell(31,1,1,'整机刚度矩阵、约束替换实验');cell(31,1,3,'待检验假设')
cell(31,2,0,'具体结构独立实现');cell(31,2,1,'设计日志、CAD版本、连接与装配记录');cell(31,2,2,'概念模型，未完成实物');cell(31,2,3,'工程实现阶段')
cell(37,6,0,'申报书篇幅如何确定');cell(37,6,1,'按学校模板和有效证据组织；页数以最终排版为准。')
# Improve equation widths and preserve editable native math.
from equations import apply as apply_equations
apply_equations(tables,NS)
for t in tables:
 for tr in t.findall('w:tr',NS):
  pr=tr.find('w:trPr',NS)
  if pr is None:pr=E.Element(_qn('w','trPr'));tr.insert(0,pr)
  if pr.find('w:cantSplit',NS) is None:E.SubElement(pr,_qn('w','cantSplit'))
# Remove forced breaks inside continuous subsections.
for i in [121,222,229,273,328,337]:
 for b in ps[i].findall('.//w:br[@w:type="page"]',NS):b.getparent().remove(b)
# The final reminder repeats the immediately preceding appendix notes.
body.remove(ps[-1])
# Static contents entries are synchronized with the final 42-page render.
for pno, page in zip(range(23,35),[5,8,11,14,27,30,33,34,37,38,39,41]):
 ps[pno].findall('.//w:t',NS)[-1].text=str(page)
for name in list(parts):
 if name.startswith('word/footer') and name.endswith('.xml'):
  footer=E.fromstring(parts[name])
  for fld in footer.xpath('.//w:fldSimple[contains(@w:instr,"NUMPAGES")]',namespaces=NS):
   fld.find('.//w:t',NS).text='42'
  for run in footer.xpath('.//w:r[w:instrText[contains(text(),"NUMPAGES")]]',namespaces=NS):
   run.find('w:t',NS).text='42'
  parts[name]=E.tostring(footer,xml_declaration=True,encoding='UTF-8',standalone=True)
# New references use stable primary records.
for s in [
 '[21] Hui T, Cuniato E, Pantic M, et al. Passive Aligning Physical Interaction of Fully-Actuated Aerial Vehicles for Pushing Tasks[C]. ICRA, 2024. 公开稿: arXiv:2402.17434. https://arxiv.org/abs/2402.17434.',
 '[22] Hunt K H, Crossley F R E. Coefficient of Restitution Interpreted as Damping in Vibroimpact[J]. Journal of Applied Mechanics, 1975, 42(2): 440–445. DOI: 10.1115/1.3423596.'
]:
 p=copy.deepcopy(ps[319]);plain(p,s);ps[320].addprevious(p)
title=ps[1].find('w:pPr',NS)
if title is None:title=E.Element(_qn('w','pPr'));ps[1].insert(0,title)
style=title.find('w:pStyle',NS)
if style is None:style=E.SubElement(title,_qn('w','pStyle'))
style.set(_qn('w','val'),'Title')
bd=title.find('w:pBdr',NS)
if bd is None:bd=E.SubElement(title,_qn('w','pBdr'))
bt=E.SubElement(bd,_qn('w','bottom'));bt.set(_qn('w','val'),'nil')
styles=E.fromstring(parts['word/styles.xml'])
for st in styles.findall('w:style',NS):
 if st.get(_qn('w','styleId'))=='Title':
  for pb in st.findall('w:pPr/w:pBdr',NS):pb.getparent().remove(pb)
parts['word/styles.xml']=E.tostring(styles,xml_declaration=True,encoding='UTF-8',standalone=True)
# Scope: only patched document, settings and replacement images change.
image_map={1:'system',2:'global',3:'geometry',4:'stiffness',5:'technical_route',6:'system',9:'mechanical',10:'contact_model',11:'sequence',12:'test_rig'}
for i,stem in image_map.items():parts[f'word/media/image{i}.png']=(ROOT/'figures'/(stem+'.png')).read_bytes()
settings=E.fromstring(parts['word/settings.xml']);up=settings.find('w:updateFields',NS)
if up is None:up=E.SubElement(settings,_qn('w','updateFields'))
up.set(_qn('w','val'),'true');parts['word/settings.xml']=E.tostring(settings,xml_declaration=True,encoding='UTF-8',standalone=True)
parts['word/document.xml']=E.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone=True)
with zipfile.ZipFile(DEST,'w',zipfile.ZIP_DEFLATED) as z:
 for n,b in parts.items():z.writestr(n,b)
(ROOT/'changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2))
with zipfile.ZipFile(SOURCE) as z:
 changed=[n for n,b in parts.items() if z.read(n)!=b]
(ROOT/'package_changes.json').write_text(json.dumps({'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'changed_parts':changed,'paragraph_edits':len(P),'table_cell_edits':sum('table'in c for c in changes)},ensure_ascii=False,indent=2))
print(DEST);print('修改段落',len(P),'表格单元格',sum('table'in c for c in changes),'包部件',len(changed))
