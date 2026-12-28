# 前置导演门禁（V1.4）｜先设计，再生成，最后验收

本流程仅适用于本 Skill 的知识、财经、科技解说及类似叙事视频。写文案、做口播或生成画面时均应走对应阶段，而不是等整片生成后才对照规则。短片可用精简的逐语义节拍表，长片必须覆盖全片；仅修订已批准素材时只改授权范围。生成前验证是创作约束，最终审片仍然必须做。

## G0：写文案前（导演构思）

先查证事实、来源、时间范围、真实数字、因果限定；明确目标观众、表达目的、时长、风格、叙事主线。先列“观众已知 → 新信息 → 如何呈现”语义大纲，逐段标记事实/分析/假设/情景，来源须能支撑对应的实际主张，不能让漂亮画面代替事实依据。每个节拍考虑：

- 是普通陈述、真正问题、数字/答案揭晓、对比、反转，还是过渡？先铺垫后揭晓；问题需要给出观众自然思考空间；避免无意义反问与重复说明。
- 信息适合怎样的动作、空间、真实证明或数据图？先为不同语义设计不同视觉家族，而不是先写一篇文章，再把所有内容塞进同一个模板场景。
- 全片观察镜头家族分布，预留关键落点和节奏对比；用户锁定原稿/已批准片段时尊重锁定，只提建议或进行授权内调整。

根据 [五层资产设计](asset-design.md) 在 G0 先建立 asset_design.assets（重点对象及参考、准确度和叙事职责），大纲每节绑定 asset_ids 或明确豁免。禁止先生成再补资产设计。

在开始起草全文前形成 `preproduction-plan.json` 的 brief、sources、outline。运行 `python scripts/check_preproduction.py preproduction-plan.json --stage outline`。门禁不通过先完善大纲；只做文案也执行这一阶段，不要求实际录音或画面。

## G1：文案完成、TTS前

对照 [口播语气与节奏规则](prosody-review.md) 修缮原文及分镜意图。同一份修缮稿拆为可朗读的语义节拍，作为 TTS、逐字字幕与画面的唯一文本源；不把音效/镜头指令读出来。每个节拍在计划中填写：

- 口播意图、句型、重音关键词、疑问尾词和语气；真实疑问用自然疑问轮廓，陈述准确有力，反转短促自然。不要机械地给所有问号升调，不破坏普通话字调。两个连续的问题应明确思考间隙及为何发问；无须显著停顿时记录理由。
- 同一个用户批准的普通叙述基准，中文约4.8字/秒；相邻段尽量一致，普通段不故意慢读。目标偏差10%复核；确有理由时才使用语术、情绪及反转释放的变化，反转后可短暂+10–20%并回归基准。计划速度是指导，实际以测量和听感裁决；扩展停顿与字词发音速度分开计算。
- 在完整语义边界安排停顿，不抢话、不断词、不提前泄题。普通气口不强制加停顿；双问思考约0.55–0.9秒；答案或数字揭晓约0.8–1.2秒；强反转约1.3–1.8秒，情境决定，允许合理例外。明确动作、声音、剪辑三个停顿层可独立或错开；语义锚点、等待时仍在发生的微动/环境声、释放词与动作、恢复节点。不要靠降语速、无意义定格或编码卡顿制造留白。
- 字幕预先逐字覆盖修缮稿，限制每行长度、自然分行；默认大字直接覆盖画面、无黑边，提前设计安全区和证据布局；通过逐字校验才合成，禁止用重复句覆盖漏句。计划问题本身、答案和数字不得提早进入字幕或画面。

补齐 script_text 与 beats，运行 `python scripts/check_preproduction.py preproduction-plan.json --stage script`。任何问题未决不得批量合成声轨；文案交付前也应执行此门禁。用户已批准音色或原音轨时保留，先生成普通陈述、疑问和反转（有则测）的短口播小样，实际听看并校正后录制/合成全量干声。

## G2：正式视频生成/批量渲染前（已锁定音频）

先锁定实测的逐句音频边界、音轨时长和帧数，绝不根据估算的字幕或任意镜头时长切音；对TTS输出执行语速、问句尾音、留白、文字/关键词核对。普通话疑问实际听感和语义优先于单个F0数值。将问句/反转/数字等语义落点映射至画面的保持、释放、恢复帧，明示独立音效/配乐的退出与返回。原音轨与已确认停顿优先锁定；仅视觉修订不得改动音轨。

全片逐镜导演表预检：

先按 [五层资产设计](asset-design.md) 为重点对象完成几何、材质、微观、光照、运动联动五项及尺度适应/物理边界；每镜明确 asset_ids 与 render_plan。纯代码CG优先原生60fps，每帧按 t=i/fps 计算；精确物体和机械/粒子/液面优先代码，复杂人物与真实叙事才优先H3。实际近/远景、动作小样通过 sample_review 才允许批量。

1. 每镜列场景家族、空间、主体、故事动作、景别/机位、运镜、视觉模式、出现的新信息、开始/结束状态、轴线/动作衔接、事实来源、字幕安全区、帧区间。镜头服务口播内容，不把抽象逻辑都变成无关的道具或相同底座、卡片。
2. 全片跨段去重（含非相邻镜头）：同章或60秒内反复出现的同一种矿坑、流水线、天平、芯片、时钟、数据卡等都要重点筛查；重复场景不因换颜色、数字、缩放或轻微转动而变新。无叙事必要的复用必须重新设计空间、主体、因果动作、机位/景别、视觉模式中的至少两项有意义维度。复用仅限有意对照、连续动作或前后呼应；写清对应旧镜头、理由与新信息/状态/动作或严格匹配的比较意图。避免一再调用同个构图，即使相距数分钟。安排全景、中特写、侧面/顶视、微距/跟拍、原生CG机制剖面、H3叙事及真实证据穿插，按语义选择，不硬凑数量。
3. 关键现实人事物有真实造型与材质依据，避免同色同背景与无意义装饰；角色外观、动作、视线、衔接要一致。根据批准风格用原生CG/H3，不用假网页、假文件或普通物品/人物截图凑证据；事实密集段优先真实新闻、官方原始文件/财报、原图表和真实数据截图。来源实际支持当下句子，在对应时刻清晰露出，不当成纯装饰，也不在答案之前泄题。精确数字/技术结构验证，概念示意明确区分。
4. **只允许小样用于预检，禁止先批量出片再靠修**。先做代表性普通陈述、疑问/反转（有则测试）、中段动作逻辑、证据密集镜头（有则测试）的真实短声画样片；生成覆盖各章节的分镜缩略图和关键帧，检查重复、镜头动态、字幕、证据、音画语义。不能用纯示意联系表代替实际播放样片。发现重复模板或落点问题就在文案、声轨、分镜或提示词层改，重检成功才批量。
5. 补齐每拍实测 voice/captions/visuals、拍间持有与恢复以及 reviews（每种小样记录实际文件、观察与结论），运行：
   `python scripts/check_preproduction.py preproduction-plan.json --stage render`
   `python scripts/check_timeline.py director-table.json --require-rhythm`
   仅当结构/硬性校验通过、样片和全片分镜语义审阅通过、没有未决缺陷才生成正式镜头。若确因能力限制无法进行某个实际样片复核，记录限制，不能标成已通过或擅自批量生成；先完成其他可执行的准备工作。若计划有变，重跑受影响的门禁。
6. 逐镜编号和生成进度、断点续跑、边生成边对照设计表，第一组实际画面发现问题立即暂停同一模板的后续镜头。修具体失败镜头，不重录/重渲染已批准无关素材。

## G3：最终验收（仍不可省略）

依据 [完整声画审查](prosody-review.md)、[QA与断点恢复](qa-recovery.md) 对照通过的导演表：全文实际文字覆盖与字幕时间，普通语速偏差、疑问语气、语义停顿及声画释放、镜头跨段重复、真实证据匹配/清晰、动作/连续性、实际视频音频与帧数。正常速度完整看片试听；能力限制如实记录；抽帧/ASR/F0仅作辅助，不能冒充全片试听。逐段关闭实际问题，再交付。只动视觉时原音轨payload哈希与帧数一致；保留原版与回退点。

## 结构与字段说明

运行 `python scripts/check_preproduction.py --self-test` 验证检查器。完整的可复制演示见 `examples/preproduction-plan.json`（虚构示例，只允许演示模式 `--demo`，不可用示例的虚拟文件冒充真实审查）。检查器的JSON报表列出具体问题、阶段、重复候选；非零退出即该阶段不得继续。项目的真实导演判断仍需填入，机器只校验结构、可量化不变量和重复风险，不会自动证明相关事实、音质、问句或美学。

- brief: audience, goal, target_seconds, style, language, target_cps。source条目 id,title, locator（原始来源链接/指定本地文件）, date。outline条目 id,chapter,kind,intent,new_info,delivery_intent,pause_intent,visual_idea,visual_family,visual_variant（可解释的区别维度；有意复用填reuse_reason）,claim_type（fact/analysis/example/scenario）,source_ids（fact必有）。
- beats: id,outline_id,text,kind（statement/question/reveal/comparison/reversal/transition）, delivery {target_cps,tone,stress[,question_ending,question_contour,rate_reason]}, pause {kind:none/thought/reveal/reversal,after,target_seconds,layers,continues,release,recover,reason,no_spoiler[,exception_reason,observed_start,observed_end]}, caption_chunks（逐字预拆）。同一个完整问题单独成拍；不可猜字词实际时间。脚本 stage 不需要录音或实际镜头；计划每个 outline ID 至少有一拍。script_text 是最终连续文本。
- render stage: 每拍 frames、voice {audio_ref,start,end,ordinary_cps,measured_review,text_verified[,rate_reason]}；实测字幕 captions [[start,end,text]]（局部秒，逐字覆盖）；visuals 每镜 {id,start_frame,end_frame,family,set,subject,action,angle,movement,mode,new_info,continuity,subtitle_safe,source_ids[,evidence{source_id,claim,crop_review},reuse{of,kind,reason,new_state}]}，逐拍局部帧连续覆盖。mode 是 cgi/h3/evidence/mixed，证据源必须能支撑claim；如片段无旁白/字幕且用户明确授权，可用项目模式说明，另行使用适应的导演表而非伪造旁白数据。
- asset_design: 见 [五层设计](asset-design.md)，assets 包含 id/name/narrative_role/reference/reference_traits/accuracy，G2 补五层、scale_adaptation、motion_dependencies、truth_boundary、sample_review。每个 outline 及 visual 绑定 asset_ids 或说明豁免，visual 明确 render_plan。G3 用 check_asset_design.py --stage final 验收 actual final_review 与 final_output。无声片用独立 asset-design-plan，不伪造声轨。
- reviews: ordinary_voice、visual_variety、motion_sample；存在 question、reversal/reveal 或 evidence 时还需 question_voice、impact_sample、evidence_sample。每项 {status:"pass",ref,observed} 来自实际小样/分镜审核；不能填计划代替实际证据。用于样片审核，不替代G3。
