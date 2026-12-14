# MATLAB绘图源码

这些脚本按科研论文和申报书的打印尺寸输出 PNG 与矢量 PDF。图形方法参考了以下公开项目：

- `hanlulong/matlab-plot-skill`：固定打印宽度、Arial/微软雅黑、矢量导出、渲染复核。
- `Wookai/paper-tips-and-tricks`：一个数据图对应一个脚本、PDF 优先、统一尺寸。
- `petercorke/robotics-toolbox-matlab`：空间变换、运动学和机器人可视化。
- `zichen929/robot-contact-control`：接触面法向、约束和接触任务结果可视化。
- `JakeCamenzuli/BEng-TNL-CM-initial-design-step`：柔顺机构参数研究和输入—输出曲线。

运行方式：

```matlab
cd('MATLAB绘图源码');
run_all
```

或在项目根目录运行单个脚本：

```matlab
matlab -batch "run('MATLAB绘图源码/make_contact_response.m')"
```

图 1、图 2 的接触响应曲线是归一化参数模型示例，不是实验数据。正式论文中应根据实测传感器数据替换参数和结果。
