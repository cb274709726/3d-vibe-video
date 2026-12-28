# 文案、口播、语义停顿、语气与全片审查

把普通解释速度、语义停顿、句子语气和停顿后释放当作同一条声画节奏曲线。参考已验收CG片头：不要用慢读代替停顿，不要每句一套戏剧腔。

## 0. 文案修缮：先写成可说、可拍的故事
保留核实事实、数字单位、时间、范围、来源、因果限定和原意；只润色表达，不擅自补事实。每段明确观众此刻知道什么、下一句为什么值得听。把过长句和密集并列拆为短而完整的口语语义段，避免机械断句、无意义反复设问、句尾残缺。数字先交代范围/对照，再在应揭晓时给出数值和单位；一组数据必须有结论。两层问题可先问大问题、留思考，再问具体猜测，最后回答，不提前说答案。陈述句用确切陈述；真问题用明确问法与问号；反转答句短而有力度。留白放在完整语义单元之间，不拉长字音。原稿、修缮稿、语义意图和非朗读导演提示分栏；事实性变化重新校核并说明原因。口播、字幕、声画从同一份修缮稿出发，导演提示不被TTS读出。用户锁定原文或音轨时只提出建议，获准才改。

## 1. 生成前：标语义、语速、停顿和释放
- 每段标 statement / question / reveal / comparison / reversal / transition；标普通语速、重音、问题结束词、应揭晓的数字/答案、预期反应、暂停层及释放恢复。
- 普通口播以用户批准的自然参考为基准。本案例中文知识/财经叙述约4.8字/秒（有效语速含自然气口，只是参考）；相邻段通常4.3–5.3，偏离基准超过10%检查，超过22%优先修。术语、外文、数字、真实人声允许合理小波动；不能机械统一每个字。以实测有效口播时长测量，不按镜头/字幕长度推断。
- 疑问句须听出是在发问，尤其「吗？」「会不会？」「……了？」、反问和猜答案。用自然重音、尾音上扬或合适疑问轮廓，开放问题也不能像陈述；不是所有问号都强制升调，不破坏普通话字调和音色。重录优先，必要时保音色地温和修正局部尾音并核对字词。
- 陈述/结论应语义清楚，重音落在关键信息，避免无意慢读。反转之后仅在有叙事理由时可短暂提速约10–20%，保持音色、字词、音高，随后回基准；已认可实例+20.6%。
- 停顿层级不是固定公式：普通换气自然流淌；双层发问或思考试0.55–0.9秒；答案/数字揭晓试0.8–1.2秒；强反转试1.3–1.8秒（24fps约31–43帧）。已认可：短问间约0.73秒、金额揭晓1秒、表针反转1.67秒。按前后铺垫、实际播放选，不每逗号问号加长停顿；弱提示短、重揭晓长。

## 2. 生成口播与画面
先生成普通句、疑问和反转的音画小样，核对真实语速、语气、落点后批量。用已批准声线；保留干声、实测词/句边界、字幕、独立配乐/拟音。实际录音起音、结束和静音为分镜时钟，不能用估算字幕时间直接切音。ASR核对关键词和完整语境，但不能证明语气。
按语义设计起势、保持、释放、恢复。完整问题说完才留白；两级发问先短停、后长停。答案、数字和字幕不能提前泄题。保持证据可读，主体/受力状态与微动、镜头减速锁定；不能把整片变成卡死静图。H3提示明确动作、微动、落点及余量；原生CG使用对象与镜头独立曲线。关键反转可配乐退下、动作保持、随后在关键词/动作结果同步恢复；不要过度重复重击或同时挤入太多声音。普通语速维持，单独处理配乐拟音，保护字头、字尾和呼吸。按实测声轨重排字幕、动作和帧数。
修订只改失败语句/镜头。保音色变速、适度调语气或重录、语音间隙短淡入淡出，重渲染关键保持/释放帧，始终保留已批准原版。不要用编码卡顿代替真正的停顿。

## 3. 验收前强制复查完整成片
不是仅查片头或样片：逐段记录实际音频/画面、跨段/段内语速、问句与陈述/反转意图、语义停顿及层级、实际释放、字幕/证据是否提前揭晓或遮挡、声画同步。正常速度完整看听；无法完整试听时明确限制，不能虚称已听看完。每镜至少代表帧，关键停顿密集抽帧，对前后上下文核验。
运行 scripts/audit_prosody.py narration_manifest.json --out prosody_review.json，对全段干声及文本、词/句/字幕时间与停顿计划审计。输出实际有效速率、长间隙、问句尾音F0、计划间隙候选。指标只用于发现问题；字幕时间可能偏移，实际词时间优先；任何问句须靠真实听感与语境裁决，不自动强制升调。
每段审查表记录 ID、voice、visual、pauses、status（verified/revised_verified/limited），以及 full_playback、limitations。修复后重核ASR、实测词起止、语速和F0、前后字幕画面、实际成片混音；完整解码、帧数、时间表、声画齐全，关闭实际问题后才验收。可选 --review adjudication.json 检查所有段均有审查记录。示例见 examples/preproduction-plan.json，音频审计输入格式见脚本顶部说明。

## G0/G1/G2 mandatory frontloading and verbatim coverage
Follow [前置导演门禁](preproduction-gates.md): before writing, plan semantic contrast/questions/reveals and distinct visual families; before TTS, lock canonical spoken script, natural rate, question contours, semantic pauses and synchronized releases; before full visual production, use measured speech and representative actual reviewed small audio/visual samples. Do not fix these only after rendering.
Build captions by exact normalized text coverage (punctuation/whitespace may differ, Chinese characters, Latin letters and digits must not be lost or duplicated). Preserve every spoken clause; only user-requested explicitly documented summary/no-caption mode may differ. Final voiced work defaults to running `python scripts/audit_prosody.py narration_manifest.json --out prosody_review.json --review adjudication.json --require-captions`. Inspect actual caption timing and intended reveal, not just text. Compare ordinary effective rate separately from deliberate quiet holds; neither artificially slowing all speech nor forcing all question tails upward is acceptable.
