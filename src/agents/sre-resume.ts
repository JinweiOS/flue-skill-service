import { createAgent, type FlueContext } from "@flue/runtime";
import { local } from "@flue/runtime/node";
import * as v from "valibot";

import sreResumeReviewSkill from "../skills/sre-resume-analyzer/SKILL.md" with { type: "skill" };

const agent = createAgent(() => ({
  model: "deepseek/deepseek-v4-flash",
  sandbox: local(),
  skills: [sreResumeReviewSkill],
}));

export default agent;

export async function run({ init, payload }: FlueContext<{ change: string }>) {
  const harness = await init(agent);
  const session = await harness.session();

  const response = await session.skill("sre-resume-analyzer", {
    args: { change: payload.change },
    result: v.object({
      approved: v.boolean(),
      summary: v.string(),
    }),
  });

  return response.data;
}
