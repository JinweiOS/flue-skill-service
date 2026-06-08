# skill服务

## 调试

```bash
npx flue run sreResumeReview --target node --payload '{"pdfPath":"test/张三-sre运维工程师.pdf"}'
```

## 打包

环境变量构建产物直接从操作系统环境变量获取

```bash
npx flue build --target node
```

## 运行

```bash
node dist/server.mjs
```

## 请求

url: `http://localhost:3000/workflows/sreResumeReview?wait=result`

method: `POST`

body: `{"pdfPath":"test/张三-sre运维工程师.pdf"}`

wait参数代表一直等待，直到大模型返回结果

示例结果

```json
{
  "result": {
    "approved": true,
    "summary": "SRE Resume Analyzer 完成对\"陈文军-附件简历.pdf\"的全流程分析。\n\n**综合评分**: 8.85/11.5 — 等级 A（优秀），Top 10%\n\n**六维度得分**:\n- 监控 8/10 | 告警 7/10 | 自动化 8/10 | 容器化 9/10 | 故障处理 7/10 | 简历质量 8/10\n- 基础分 7.85 + AI 加分 +1.0（LLM应用 + AI Agent + AI IDE）\n\n**核心亮点**: K8s 生产环境经验突出（9/10），独立开发 LangChain+RAG 的 K8s AIOps Agent，量化成果密集（故障恢复↓90%、构建效率↑35%等）。\n\n**输出目录**: `processing/陈文军_江苏大学_信息安全_27届/`\n- extracted.json — 结构化简历数据\n- score.json — 详细评分与证据\n- analysis.json — 优势、劣势、亮点、问题\n- suggestions.md — 按优先级分类的优化建议 + AI 加分提升路径\n- interview_questions.md — 10 道个性化面试题（实习3+项目4+技能3）\n\n**关键改进方向**: 补充公有云平台经验、深化告警体系设计、补充 RCA/Postmortem 方法论、AI IDE 量化数据。"
  },
  "_meta": {
    "runId": "workflow:sreResumeReview:01KTK65K4F437GNME0X02GTQTV"
  }
}
```
