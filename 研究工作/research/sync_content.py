from pathlib import Path
import json
p=Path(__file__).resolve().parent
s=(p/'content.py').read_text()
s=s.replace("TITLE='面向桥梁壁面接触检测的无人机被动柔顺末端机构设计与稳定接触研究'","TITLE='无人机桥梁壁面接触检测被动柔顺末端设计与稳定性研究'")
s=s.replace('约8.22 N','约8.67 N').replace('由96组降为88组','由96组降为52组')
s=s.replace('取消阻尼后峰值的95%分位数由约12.40 N升至15.01 N。这些结果支持继续研究预紧与耗能的协同作用，也提示需保留性能权衡。','取消阻尼后的峰值95%分位数约13.14 N，与P的13.22 N接近，说明本批场景尚不能支持“增加阻尼必然改善峰值”的判断；阻尼效果将作为后续实验问题保留。')
s=s.replace('最低摩擦系数为μ_min、法向力下界为F_min、刚度相对误差为τ','最低摩擦系数为μ_min、法向力下界为F_min、导向摩擦预算为F_g、刚度相对误差为τ')
s=s.replace('、τ=0.10及本次P的法向力下界约3.38 N','、F_g=0.10 N、τ=0.10及本次P的法向力下界约4.12 N')
s=s.replace('约333–359 N/m','约389–406 N/m').replace('中点约346 N/m','中点约398 N/m')
s=s.replace('拟通过整机标定和壁面试验检验其可迁移性','拟通过整机标定和壁面试验检验导向摩擦预算及其可迁移性')
s=s.replace('这里的解析式来自对本设计的力矩平衡','式中面内向量按倾斜梯度的共轭广义力方向定义。这里的解析式来自对本设计的力矩平衡')
s=s.replace('整套几何按材料密度估算约285 g','整套几何按材料密度估算约285 g')
(p/'content.py').write_text(s)
print('Application claims synchronized to final, friction-budgeted study.')
