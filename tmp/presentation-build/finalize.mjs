import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const SKILL_DIR='/Users/sabindaryal/.codex/plugins/cache/openai-primary-runtime/presentations/26.1110.11613/skills/presentations';
const workspaceDir='/Users/sabindaryal/Downloads/smart-refrigerator-manager-02-main 2';
const candidatePath=path.join(workspaceDir,'tmp/presentation-build/candidate.pptx');
const finalPath=path.join(workspaceDir,'output/presentations/Smart-Refrigerator-Manager-Group-10-Presentation.pptx');
const stagingDir=path.join(workspaceDir,'tmp/presentation-build/.codex-finalizer');
await fs.mkdir(stagingDir,{recursive:true});
await fs.mkdir(path.dirname(finalPath),{recursive:true});
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL_DIR,'container_tools/artifact_tool_utils.mjs')).href);
const result=await finalizePresentation({
  explicitTotalSlideCount:15,
  requiredNativeTableOwnerSlides:[],
  requiredNativeChartOwnerSlides:[],
  workspaceDir,
  candidatePath,
  finalPath,
  pythonExecutable:'/Users/sabindaryal/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',
  integrityValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
  fontPolicy:{basis:'design',families:['Arial']},
  verifyArtifactToolImport:true,
  receiptPath:path.join(stagingDir,'Smart-Refrigerator-Manager-Group-10-Presentation.validation.json'),
});
console.log(JSON.stringify(result,null,2));
