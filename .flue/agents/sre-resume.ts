// .flue/agents/my-skill-api.ts
import type { FlueContext } from "@flue/runtime";
import { local } from "@flue/runtime/node";
import { Bash } from "just-bash";
import { readFileSync } from "fs";
import { resolve } from "path";

import * as v from "valibot";

export const triggers = { webhook: true };

export default async function ({ init, payload }: FlueContext) {
  const agent = await init({
    // local sandbox：挂载宿主文件系统
    // agent 能读到 .agents/skills/my-skill/ 下的所有子文件
    // sandbox: () => new Bash(),
    model: "deepseek/deepseek-v4-flash",
  });

  const session = await agent.session();

  // 用路径方式引用目录 skill 的入口文件
  const result = await session.skill("sre-resume-analyzer/SKILL.md", {
    args: { input: payload.input },
    result: v.object({
      output: v.string(),
    }),
  });

  return result;
}
