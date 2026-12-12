维护者：Codex，2026-12-12T01:47:11.928408+00:00。12 月 12 日生产复核，基线 ba72a23，私有 shadow-state 检查点 48913798324，170 源 163 正常 7 异常。法巴 48862437243 抓 14 增 1，喜马拉雅 48847773465 抓 14 增 5，摩根大通 48795074750 抓 12 增 2。公开 9e7f5d6 全量 170 XML 与 OPML 字节一致，5094 条，三源新增 GUID 均已在对应 RSS。BNY 48836593731、CEPR 48840351515、Julius 48889976998 返回 403，Capital Group 有机构资格要求，HSBC 依约跳过。世界银行 48911523241 和 48913798324 均超时，HBR 未提取。

部署状态：提交时为候选，公开 runtime-cloud.yml 的 ref 和私有检查点为验收依据。新版本只调整世界银行三个固定接口默认时限至 30 秒，九期响应含债务空记录，稀疏才补查。摩根大通改同一 APAC 栏目 recent 接口，约束 100 条、路径、日期和起点。HBR 按 The Big Idea 当期及往期标题改规则，至少 30 条。保留订阅、历史和相位。

验证：生产副本使用 ops/run_cycle.py --mode fixtures --repair-legacy-recipes 逐源回放真实响应。世界银行 2 请求 24/0，摩根大通 100/2，BNY 3/1，输入哈希未变。HBR 只通过结构样例，当前直连 403。 FONTCONFIG_PATH=/tmp/fonts OPENFEED_CHROMIUM_PATH=/tmp/chromium python -m pytest -q tests，544 通过，1 条依赖弃用告警。副本两次迁移验证 170 个来源相位和 5619 条 GUID/首次发现时间未改。 证据见 latest-snapshot.json 和上述 GitHub 运行。

未完成：新版本生产抓取验收。核查下一生产检查点的 source_sha、规则版本、分源运行和公开 XML。BNY 本地可读，生产仍拒绝，禁止将回放作线上成功。CEPR 和 Julius 保留原范围，不绕过资格或挑战页面。

下一步：跟踪 PUB-20261212。如发生回退，恢复工作流原 pin ba72a23 并从 feed_revisions 定向恢复 HBR 和 JPM 上一版规则，不回滚生产数据库。
