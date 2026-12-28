# 五层资产设计与渲染路由（V1.4） / Five-layer asset direction

适用于所有重要叙事对象（人物、产品、工业构件、可视化数据实体、建筑/环境主体），并非每颗螺丝或背景粒子都必须独立立项。重要对象先从语义节拍识别，不等出片后画质补救。纯证据、文字过渡或无重点三维对象的镜头可明确说明豁免，不可把重要物体漏掉。

## 五层必须同时设计

| 层 | 前置设计内容 | 验收依据 |
|---|---|---|
| 几何 geometry | 参考外形与比例、厚度、倒角、缝隙、分件、活动轴、接触边界；不确定内部标为概念示意 | 近远景轮廓、装配关系、空间遮挡、结构准确度 |
| 材质 material | 区分金属/介电质/漆膜/玻璃/织物/皮肤；指定颜色、粗糙度、金属度、透明/折射、磨损程度；不把所有表面做成塑料或镜面 | 不同材料同光下可凭反射形状识别；不过曝、不假发光 |
| 微观 micro_detail | 依据材料选择拉丝、车纹、纤维、刻印、毛孔、表面加工纹；在物体/UV空间绑定；用固定种子、mip/各向异性过滤、像素足迹衰减高频法线 | 微距可读，远景减少高频；纹理随物体而动，不漂、不闪 |
| 光照 lighting | 面光源/软阴影、环境反射、轮廓光、色温反差、接触阴影；光带揭示真实边缘和材质，粒子/液面亮度随动作 | 视觉清晰、接触到位、高光合理不过曝、无黑块/噪点；场景不是统一霓虹色 |
| 运动联动 motion_link | 同一时间参数驱动物体、关联零件、形变、接触/遮挡、阴影与反射、粒子、衣发/风；真实可识读的起因→动作→结果。镜头独立取样 | 无穿帮/无故漂浮、重复回放、断裂；关键动作落在语义或声音锚点；停顿保留适当微动 |

真实对象记录源图/官方资料和实际可见特征；不把模型推测称为真实内部结构或测量结果。虚构对象按原创设计；真实人物需依据与身份一致性，不以 Nobody 固定人物误称任意身份生成器。用相近或最大出现尺度、远或最小尺度测试，不硬要求每个背景资产都拍微距；重用资产应随叙事切换有意义机位、动作、状态。

## G0 / G2 / G3

- G0：先列重点资产清单和关联语义节拍，填 name、narrative_role、reference、reference_traits、accuracy（reference/concept/fiction）。每个大纲节拍写 asset_ids 或 asset_exemption。
- G2：逐资产填写五层 layers、scale_adaptation、motion_dependencies、truth_boundary。与实际分镜 association 匹配：每镜 asset_ids（或豁免），render_plan。先制作代表性短样，实际看近/远景、动作、材质、灯光、语义准确度，通过后才批量。记录 sample_review，不把方案当验证。对需要呈现的精确数字/文字和资料继续实行证据及字幕门禁。
- G3：在实际成片各相关镜头再审五层、跨镜连续性、速度、暂停与高频反光，填写 final_review、final_output；记录实际视频、帧数和全解码，常速审片条件不足就实事求是说明限制。

对于有口播项目，check_preproduction.py 同时检查 asset_design 与 G0/G2；只做无声 CGI 试镜时使用独立模型并不伪造 TTS。无声项目每个 shots 项填写正整数 frames；最终 decoded frames 必须等于计划总帧数。参考 [asset-design-plan.json](../examples/asset-design-plan.json) 与 [preproduction-plan.json](../examples/preproduction-plan.json)。前者是虚构示例，不能冒充真实证据。

```bash
python scripts/check_asset_design.py asset-design-plan.json --stage outline
python scripts/check_asset_design.py asset-design-plan.json --stage render
python scripts/check_asset_design.py asset-design-plan.json --stage final
python scripts/check_asset_design.py --self-test
```

## 按镜头选择渲染方法，而非默认 H3

- 纯代码 CGI（Three.js/Sculta/Blender/自定义渲染器）：精确结构/比例/数值/世界坐标文字、机械装配、具确定运动的粒子或液面、工程剖面、产品可控运镜。已经达到质量的镜头直接交付，**不需要 H3 再次渲染**，避免几何、细节、字和动作漂移。
- H3/Tela：复杂人物、表演、自然真实场景及需要模型优势的镜头；先参考帧与动作小样确认身份、服装、道具、速度及连续性。H3 不替代精确数据和工程结构；合成方案可把精确图层留在代码渲染。
- 纯代码优先原生 60fps（尤其机械、粒子、液体）。先确定最终帧率、时长和采样，帧 i 直接使用 t=i/fps；粒子随机数由固定种子或时间/ID确定，物理求解时间步与显示帧率解耦；绝非用 24/30fps 重复或 AI 补帧声称原生 60。保留源文件与渲染日志、FFprobe 实际帧率及完整 decode。60fps 不合适（用户指定、电影动感、预算/混合叙事）才明确理由选 24/30。H3 核验实际输出帧率，混合 master 统一 CFR 时如有重复/转换/插帧，记录方法与来源，不虚称全片原生60。
- 景深、时间多重采样、动作模糊、色调/Bloom 根据可读性选用；半浮点后处理可能因无效法线/NaN产生黑块，先分别测试渲染器原画与后处理，修复，不交付故障帧。细节贴图 mip/各向异性、像素足迹与抗锯齿结合，不增加无意义微纹理。
- 用 [五层CG辅助代码](../assets/code-cg/five-layer.mjs) 的时间采样、随机种子、细节衰减、归一化时间和径向液面示意作为可选的基础组件；按项目适配，非通用物理求解器。对比版本固定时间、种子、相机、叙事、光源基线，只改待测试层；逐帧/局部复核。

## 实测迁移经验（不附带私人项目/视频，不承诺拟真或模型兼容性）

- 稀土电机：磁瓦曲面刻印、拉丝/磨损、铜线与轴钢差异；装配缝隙暗化和磁场线淡出属于视觉近似，不是电磁场仿真。材质-only 与讲解版同帧隔离；41秒片头只换目标168帧、保留其余画面与原声。
- 原创晶圆移载：程序化晶粒纹理、角度相关彩色高光、叉架和承接销状态机；晶圆光学/机械均为概念，不宣称实物工程图。
- 玻璃滴管：真实网格壁厚与液滴时间轨迹、径向波纹动态网格和飞溅；是液体视觉近似，非计算流体力学。嵌套透明材质的渲染限制应预览核对。
- 科幻城市与能源舱：按固定种子生成幕墙、远近建筑、轨道、独立旋转环和粒子时间轨迹；结构、材质与高光在同一时钟运动。60fps 两场景样片 9 秒、540 帧完整解码，非 H3、非插帧，不代表实测能源技术。
- 案例灵感来自 [Nobody](https://github.com/EddizEge/nobody) 的[微观表面尺度](https://github.com/EddizEge/nobody/blob/main/src/hucre/kubbe.wgsl)、[区域灯光](https://github.com/EddizEge/nobody/blob/main/src/cizici/studyo.ts) 和分层建模思路。这里的辅助代码是独立实现，不包含 Nobody 人体测量数据或源码；不是移植其完整 WebGPU 引擎。

