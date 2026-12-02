import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { buildBatch, buildCover } from "./m02_slide_content.mjs";

const [root,modules] = process.argv.slice(2);
const artifact = path.join(modules,"@oai","artifact-tool","dist","artifact_tool.mjs");
const { Presentation, PresentationFile } = await import(pathToFileURL(artifact).href);
const stage=path.join(root,"work","m02_build");
await fs.mkdir(stage,{recursive:true});
const presentation=Presentation.create({slideSize:{width:1280,height:720}});
buildCover(presentation,root);
await buildBatch({presentation,input:{root,start:2,end:25}});
const draft=await PresentationFile.exportPptx(presentation);
await draft.save(path.join(stage,"draft.pptx"));
console.log("draft",presentation.slides.items.length);
for(const [index,slide] of presentation.slides.items.entries()) {
  try {
    const png=await presentation.export({slide,format:"png",scale:.7});
    await fs.writeFile(path.join(stage,"page-"+String(index+1).padStart(2,"0")+".png"),new Uint8Array(await png.arrayBuffer()));
  } catch (error) {
    console.log("preview",index+1,error.message);
  }
}
