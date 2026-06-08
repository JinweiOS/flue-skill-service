import {
  createAgent,
  type FlueContext,
  type WorkflowRouteHandler,
} from "@flue/runtime";
import { local } from "@flue/runtime/node";
import * as v from "valibot";

import sreResumeReviewSkill from "../skills/sre-resume-analyzer/SKILL.md" with { type: "skill" };

const agent = createAgent(() => ({
  model: "deepseek/deepseek-v4-flash",
  sandbox: local(),
  skills: [sreResumeReviewSkill],
}));

export default agent;

export async function run({ init, payload }: FlueContext<{ pdfPath: string }>) {
  if (!payload.pdfPath || payload.pdfPath.trim() === "") {
    return { approved: false, summary: "pdfPath 为空，未执行分析" };
  }

  const harness = await init(agent);
  const session = await harness.session();

  const response = await session.skill("sre-resume-analyzer", {
    args: { pdfPath: payload.pdfPath },
    result: v.object({
      approved: v.boolean(),
      summary: v.string(),
    }),
  });

  return response.data;
}

export const route: WorkflowRouteHandler = async (_c, next) => next();
