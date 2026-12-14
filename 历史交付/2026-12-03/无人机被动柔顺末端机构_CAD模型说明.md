# 无人机被动柔顺末端机构 CAD 模型说明

## 模型构成

模型包含以下零件/组件：

1. 上部承载板
2. UAV 载荷适配座
3. 中心导向套筒与滑杆
4. 三组平行压缩弹簧
5. 弹簧上下座与预紧座
6. 三组机械限位柱与缓冲帽
7. 下部浮动平台
8. 中心球铰与球窝
9. 力传感器
10. 4 片纵向柔性叶片与横向约束路径
11. 3 组阻尼筒及调预紧卡环
12. 传感器卡环、探头与可更换耐磨接触面
13. 线缆应力释放座

工况模型另包含桥梁盖梁/梁侧段、四旋翼平台、接触试验台，以及单轴弹簧、三斜撑 RCC 和本项目复合柔顺三类候选机构。

## 文件

- `compliant_end_effector_assembly.step`：整机装配体
- `compliant_end_effector_assembly.stl`：整机网格预览
- `single_compliant_support_unit.step`：单组柔顺支撑单元
- `scene_cad/bridge_segment.step`：桥梁梁段与局部缺陷接触对象
- `scene_cad/mission_uav.step`：四旋翼平台与载荷接口
- `scene_cad/test_rig.step`：可调速接触试验台
- `scene_cad/candidate_*.step`：三类候选柔顺机构
- `single_compliant_support_unit.stl`：单组支撑单元网格
- `parts_step/`：分零件 STEP
- `engineering_drawing.pdf`：带尺寸栏、材料假设和设计状态的工程图
- `engineering_front.svg`、`engineering_top.svg`：OCP 隐藏线投影源
- `renders/`：轴测、爆炸、正投影、俯视和接触场景渲染
- `dimensions.json`：当前概念尺寸
- `build_cad_model.py`、`augment_cad_outputs.py`：参数化建模源码
- `build_scene_models.py`：桥梁、无人机、台架与候选机构建模源码
- `render_blender.py`：统一材质、灯光、正交相机和接触时序渲染源码

## 使用限制

当前尺寸为方案级设计值，未完成：

- 弹簧疲劳寿命与失稳校核
- 球铰承载能力校核
- 公差链与装配干涉分析
- 紧固件、轴承和密封件最终选型
- 无人机载荷接口与检测头真实尺寸复核

因此，本模型可用于方案论证、三维装配展示和后续详细设计输入，不是加工放行图。
