
## 2026-12-12 生产复核和修复候选

12 月 12 日生产复核，基线 ba72a23，私有 shadow-state 检查点 48913798324，170 源 163 正常 7 异常。法巴 48862437243 抓 14 增 1，喜马拉雅 48847773465 抓 14 增 5，摩根大通 48795074750 抓 12 增 2。公开 9e7f5d6 全量 170 XML 与 OPML 字节一致，5094 条，三源新增 GUID 均已在对应 RSS。BNY 48836593731、CEPR 48840351515、Julius 48889976998 返回 403，Capital Group 有机构资格要求，HSBC 依约跳过。世界银行 48911523241 和 48913798324 均超时，HBR 未提取。

新版本只调整世界银行三个固定接口默认时限至 30 秒，九期响应含债务空记录，稀疏才补查。摩根大通改同一 APAC 栏目 recent 接口，约束 100 条、路径、日期和起点。HBR 按 The Big Idea 当期及往期标题改规则，至少 30 条。保留订阅、历史和相位。

生产副本使用 ops/run_cycle.py --mode fixtures --repair-legacy-recipes 逐源回放真实响应。世界银行 2 请求 24/0，摩根大通 100/2，BNY 3/1，输入哈希未变。HBR 只通过结构样例，当前直连 403。

核查下一生产检查点的 source_sha、规则版本、分源运行和公开 XML。BNY 本地可读，生产仍拒绝，禁止将回放作线上成功。CEPR 和 Julius 保留原范围，不绕过资格或挑战页面。

## 2026-11-16T01:40:00+00:00 用户本机交接门禁 PASS（REL-008 收尾观察期）
用户本机运行 maintenance_snapshot.py（168/160/8/0 paused；证据 20261116T013934692522Z.json）并追加观察块后，tools/check_handoff.py PASS。注意本机 work/local-trial/source 非 git 仓库，PASS 不等于生产/网站可用性声明；8 个 error 源已登记（2 个已知 403 + 6 个待侦查），均未代改。观察一个 12h 周期；逐源侦查须另行授权。

## 2026-11-16T01:31:00+00:00 生产 pin 切换完成（已上线）
用户随后授予对 kobolibra/openfeed-feeds 的写权限（token 复测 permissions push:true/admin:true）。本轮完成：
- ✅ 公共仓 push：f4e97fb → ec2b4aa（.github/workflows/runtime-cloud.yml:193 与 private-source-probe.yml:43 两处 ref 14d068b0cf → 22b0142aef（本轮合入的测试 SHA，525 passed））；已用 git object（git show origin/main:<path>）逐行核验远端内容；raw.githubusercontent CDN 缓存稍滞后，勿以之为准。
- ✅ 生效口径：2026-11-16T01:27Z 之后创建的 run 即检出 22b0142；此前 waiting 的 run（按触发时快照）可能仍用旧 pin，无功能性影响。
- ✅ 私有侧：源码 main=d899cf2（代码 22b0142 + 模板 6b3eca7c + 阻断留档）；模板 pin 与生产一致。
- 未动：workflow 逻辑/cron/EXPIRY/Secrets/keepalive/数据库/shadow-state/GUID/相位/发布地址；未强推；与公共仓历史仅 fast-forward 一发提交。
- 待观察：切换后一个正常 12h 周期（北京时间夜间 20/22 槽 + 次日早槽）——healthy 数不降、CEPR/Julius 仍单列 403、无新增 access barrier 误报；raw CDN 缓存可忽略，以 API/ls-remote 为准。
- 门禁：latest-snapshot.json 仍未刷新（本 sandbox 无本机管理镜像/令牌）；check_handoff 仅 FAIL 快照两项；请用户本机补跑 tools/maintenance_snapshot.py && tools/check_handoff.py 完成 REL-008。

证据：公共仓提交 ec2b4aa98c69f6033e772dafa2eea10d492ab5ac；私有仓 main=d899cf2；25/25 access_barriers 测试；525 passed。

## 2026-11-16T01:30:00+00:00 生产 pin 切换（模板已落地；公共仓 403 被拒，未生效）
用户指令“马上给我全面改好”。结论先行：源码已合并且测试通过；生产切换只做一件事——把公共仓两处 workflow 的 openfeed-runtime ref 从 14d068b 改为 22b0142（本轮合并、25/25 测试、525 passed 的同一 SHA）。
- ✅ 已完成：① 私有源码 main=22b0142；② 私有部署模板 ops/public-wrapper.yml pin 由 b9516dab → 22b0142（提交 6b3eca7ce — push 到 openfeed-runtime main OK）；③ 本地/openfeed-feeds 两个文件各一行已改：.github/workflows/runtime-cloud.yml:193、private-source-probe.yml:43 → 22b0142aefcd278f23886774a6215e2423075494，本地提交 ec2b4aa98c69f6033e772dafa2eea10d492ab5ac。
- ❌ 阻断：git push 公共仓 kobolibra/openfeed-feeds → GitHub 403 “Permission to kobolibra/openfeed-feeds.git denied to kobolibra”。本 token 对该公共仓**无 Contents 写权限**（对私有仓有写权限已验证：6b3eca7 push 成功）。未改公共仓任何远端状态；生产仍 checkout 14d068b0cf3fa3239c3862bec10bd048d13664be。
- 用户需任选：A）手动把上述两行 ref 改为 22b0142aefcd278f23886774a6215e2423075494 并 push（约 2 分钟；或 git am /home/user/openfeed-pin-22b0142.patch）；B）提供对 kobolibra/openfeed-feeds 具备 Contents:write 的令牌，由 agent 代推；C）不切换——本轮改动仅“提取0条”升级为“Source access barrier”分类，不触及抓取语义/RSS。
- 未改动任何：workflow 逻辑、cron/接续门禁、Secrets、EXPIRY、数据库、shadow-state、GUID/相位/发布地址；公共仓远端内容与推送历史零变更。
- 门禁（量名更新见 handoffs/latest.md）：snapshot 仍过期/指纹不符（本 sandbox 无 127.0.0.1:8765 与 .openfeed-local 令牌）；check_handoff 仍仅 FAIL 该两项，未伪造快照。沙箱重建时 .git remote 配置曾丢失，已重建 origin（无仓库内容变更）。

证据：/home/user/openfeed-pin-22b0142.patch；public 端 403 原文见交接；模板提交 6b3eca7ce；源码合并 22b0142。

## 2026-11-15T11:40:10+00:00 第10轮·访问受阻阻断页识别扩充（代码已合并进 main，未部署）
本轮为代码级优化，非生产部署事件。改动仅限 openfeed/access_barriers.py 与 tests/test_access_barriers.py（+13 项实测签名/负例回归）；未改 workflow、Actions pin、数据库、来源配置、调度相位、RSS/OPML 地址。生产仍固定运行用户私有流程 pin 的源码（CLOUD 系列记录中的 pin），新签名要等用户按既有发布流程 pin 新 SHA 后才对云端生效。
- 动机：对已交付 rssweball 清单的全量剩余复核（2026-11-15 19:18 北京时间，60 条问题行全部重测）实证：Cloudflare“Attention Required”家族、Akamai Edgesuite“Access Denied / you don't have permission to access”、CloudFront“The request could not be satisfied”、Vercel Security Checkpoint、Aliyun WAF（meta aliyun_waf_aa）、Akamai“The requested URL was rejected”等 200 状态阻断页，此前全部落入通用“提取 0 条”失败，无法与内容空结果区分。
- 实现与护栏：扩展 reject_access_page，增加 access_denied 与 waf 两类 kind（challenge/captcha/login_wall 行为不变）；所有签名继续受既有强护栏约束——页面 ≤ 300,000 B、去脚本样式后可见文本 ≤ 2000 字、无 ≥ 250 字真实 article；Akamai/CloudFront/URL-rejected 均要求显式标题 + 特征句双证据；Aliyun 无稳定标题，只认 WAF 指纹（aliyun_waf_aa / --aliyun-zoom-ratio / aliyun_waf）且 aliyun 字样 ≥ 5 次；URL-rejected 还要求整页 < 5000 B。这些组合在真实文章页中不会出现。
- 真实抓取验证：将 2026-11-15 平台实际抓取的 40+ 份页面逐一过新签名函数——阻断页全部正确分类（challenge 16 份、access_denied 6 份、waf 5 份）；内容页零误判（Schroders SSR 230,798 B 列表、Hudson 107,302 B 职位卡、Workday 1,568,419 B、Broadridge 408,156 B 空结果页、BridgeWater 13,623 B、Bestblogs 229,945 B 登录骨架、Franklin 156,299 B React 壳）。Scholar 验证页（origin-trial 证据不足）与 nginx 5xx 壳页有意不收录，维持原分类，避免误伤讨论这些错误的真实文章。
- 验证：python3 -m pytest tests/ → 525 passed；2 failed 仅为 tests/test_live_picker_end_to_end.py 与 tests/test_picker_to_rss_full.py（Chromium 未安装，与改动无关）；4 skipped；access_barriers 专项 25/25。Linux 生产基线为 524，本轮等价（改动只增不改既有行为）。
- 门禁缺口（如实记录，未伪造）：本会话 sandbox 无法访问本机管理镜像 127.0.0.1:8765 与 .openfeed-local 管理令牌，docs/maintenance/latest-snapshot.json 无法刷新（仍为 2026-11-06T16:46:31Z，> 24h 且 source_sha256 与当前工作树不符）。tools/check_handoff.py 预计 FAIL 两项（快照过期、源码指纹不符），交接不得宣称完成；需用户本机服务在线时运行 python tools/maintenance_snapshot.py && python tools/check_handoff.py 复核，并确认生产 pin 的 SHA 是否切换。
- 观察项：docs/maintenance/optimization-20261106/test_environment_clock.py 存在前置损坏导入（from production_relay_logic import claim；该模块不在仓库中），任何环境下都会导入失败，与本次改动无关；建议用户在有权限的机器上单独核对该交付物，超出本轮范围，未擅改。

证据：/home/user/rssweball_audit/probe_r10_*.bin（平台 2026-11-15 实战抓取，40+ 份）；openfeed/access_barriers.py；tests/test_access_barriers.py。


## 2026-11-06T16:46:30.154354+00:00 用户要求20分钟试运行（当前有效）
现有openfeed-publication-interval环境wait_timer已从10改20，并独立GET验证20。没有修改workflow、应用pin、数据库、每轮6源上限、来源12小时相位或RSS地址；等待仍不分配运行机。原生cron每小时兜底保持。已有等待轮可能仍使用进入时的旧计时，后续新等待按20分钟；完整20分钟自动接续效果尚待正常运行观察，不能仅凭配置读回声称完整新周期已验收。原脚本/工作流内10分钟为最低防风暴门槛，实际等待由环境20控制；以后维护不得用旧prepare_environment脚本或旧10分钟记录恢复环境。理论每日约72轮，实际受队列与启动开销影响；关注积压、429重试及源新鲜度，不能承诺432理论容量就是实际吞吐。回滚仅将同一环境wait_timer恢复10，不回滚任何DB。
证据：/Users/time/Documents/Codex/2026-11-05/users-time-documents-codex-2026-10-3/work/interval-20m-20261107/environment-before.json、environment-after.json。

# 当前状态：云端生产与Actions效率优化已验收（2026-11-06T15:36:38.594329+00:00）

云端生产持续运行，本机 http://localhost:8765/ 保留管理界面；本机不自动抓取或发布。原RSS/OPML地址、来源范围、GUID/首次发现时间与12小时刷新相位均不变。用户授权长期免费运行；源码/SQLite/配方/日志私有，计算仍用公共标准ubuntu-latest，未启用收费，私库三个Actions入口全停用。

本轮实际部署：公开workflow bf568e72fcf9a59f8384140a924592dd9d81cc79，抓取源码固定14d068b0cf3fa3239c3862bec10bd048d13664be。独立authorize/runtime/interval任务；平台环境openfeed-publication-interval等待10分钟后才给interval分配运行机。实测waiting时runner_id=null，释放后签名自动接续，已连续运行数小时。原生cron实测有长延迟，因此只保留每小时兜底，不能退回纯cron并宣称可靠。

- 旧4个样本每轮空占225–459秒；新完成样本平均运行机时间181.3秒，旧样本595.8秒，观察样本下降69.6%。批次不同，此数不承诺所有负载均有同样降幅。等待阶段已确认不占运行机。
- 标准库只读预检：无任务直接退出，不安装依赖、不建容器、不写DB checkpoint；只有发布任务时跳过抓取容器。HTTP批次按需启动隔离浏览器；13个browser源保留原安全隔离，提前覆盖本轮可能到期的浏览器任务，避免漏准备。
- 仅缓存公开PyPI依赖，不缓存私有应用镜像/源码/数据库/日志。授权任务只取relay-cursor.json，不重复下载SQLite；触发Actions写权限仅给独立interval任务，抓取任务仅contents/pages写权限。没有新Secret，沿用已授权HMAC；移除计时规则或过早释放会拒绝接续，防止运行风暴。
- Git全局并发组、快进CAS、源身份/phase/GUID保护均保留；游标遇管理修改竞争只重置未被接受的本地元数据副本，不回盖远端DB。失败证据只写独立私有诊断分支，无公开日志artifact。
- Linux完整测试524通过；首次附加Docker smoke发现YAML缩进错误，未部署，修复后独立Docker实测42200002379通过（HTTP计划15.199秒、浏览器额外47.968秒、零真实来源请求/输入不变）。配置/计划/生命周期13项、环境时钟/签名权限30项专项通过。Mac宽回归519通过/6个浏览器受系统权限限制，另外3个mock响应测试通过；以Linux实际结果为跨平台验收，不能隐去本机限制。

最新数据：{'feeds': 168, 'items': 4106, 'status': {'error': 2, 'healthy': 166}, 'original_4102_guid_first_seen_preserved': True, 'scope_phase_unchanged': True}。本机同步：{'status': 'synced', 'checked_at': '2026-11-06T15:35:42.391751+00:00', 'cloud_run_id': '42243184972', 'database_sha256': '1fa361faa6187f99901aac6707c985bfcc34927fabe8741e871575cb9bef6c23'}。Julius、CEPR403继续单列，保留历史；Man/Eurasia/Cantor已删除，不得从旧171源包恢复。真实管理编辑->云提交未用测试性生产改动验收，原隔离测试和实际读取同步仍有效。

证据：/Users/time/Documents/Codex/2026-11-05/users-time-documents-codex-2026-10-3/work/optimization-20261106；final-receipt.json、live-efficient.json、baseline-times.json、linux-full-524-42198839355.log、linux-probe.log、environment.json、privacy-cost-storage.json。正式交付：/Users/time/Documents/Codex/2026-11-05/users-time-documents-codex-2026-10-3/outputs/OpenFeed-cloud/Actions优化验收-20261106.json。

回滚只换工作流/代码并保留最新云DB；已知可用旧签名relay可暂时恢复，代价是恢复空等。纯cron实验不作为可靠回滚点。用户本机管理桥、个人VPN和Reader订阅无需改动。长期平台可用性及用途规则仍受GitHub约束，本轮优化不构成永久托管承诺。
下一步：持续正常周期质量观察，独立研究两源403；不重复迁移、不启用私库高频计算、不为省时削弱来源质量或浏览器隔离。

## 2026-12-12 列表完整性及日期

第二轮复查补齐 DBS Global Economics 同页置顶和分类记录，逐项校验分类与链接。Azimut 按意大利语月份、Redwheel 按日期栏读取完整年月日。在 48913798324 的生产副本上以 ops/run_cycle.py --mode fixtures 回放，DBS 8→12，较库新增 4 条；Azimut 8/8、Redwheel 12/12 均有日期，三源无原卡片链接丢失。首次及重复迁移均保留 170 源相位和 5619 项历史身份。Chromium 140 + python -m pytest -q tests 全部 547 项通过。核验新版本分源运行及发布，保留 403 和机构限制记录。DBS 补齐的四个卡位与较库新增四条为不同统计口径。
