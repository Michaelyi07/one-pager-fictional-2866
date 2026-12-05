// S1-BRAND-019 One-Pager Builder — Figma plugin v1.
// Builds A4 portrait frame with 6 content blocks; every block has editable
// text layers named BLOCK_B1..B6 (no flattened text). Writes a live Build Report.
const SPEC = {
  errors: [],
  pageName: "One-Pager A4",
  reportName: "Build Report v1",
  frame: { w: 840, h: 1188, m: 56, gap: 20 },
  colors: {
    ink: "#16243A", accent: "#C0563A", muted: "#5B6B80",
    line: "#C9D2DE", paper: "#FFFFFF", panel: "#F4F7FA"
  },
  fonts: ["Noto Sans SC", "Microsoft YaHei", "SimHei", "Arial"],
  disclaimer: "All figures below are fictional demonstration placeholders pending client-confirmed data.",
  blocks: [
    {
      id: "B1", key: "brand_proposition", heading: "B1 · OUR PROPOSITION", y: 150, h: 96,
      lines: ["A resource connection platform where XX member companies turn space into opportunity."],
      size: 24, weight: 700, color: "ink"
    },
    {
      id: "B2", key: "core_values", heading: "B2 · THREE CORE VALUES", y: 262, h: 190,
      lines: [
        "01  Trusted — A vetted member community of XX member companies, built on verified profiles.",
        "02  Connected — Demand and supply matched across XX partner organizations in XX industries.",
        "03  Actionable — From introduction to follow-up, every opportunity moves through a clear workflow."
      ],
      size: 15, weight: 400, color: "ink"
    },
    {
      id: "B3", key: "member_benefits", heading: "B3 · WHAT MEMBERS GAIN", y: 468, h: 200,
      lines: [
        "A verified member profile visible to XX peer companies",
        "XX curated resource matches per quarter",
        "An SOP workbench and knowledge base for repeatable execution",
        "A mini-program member portal and a dashboard for visibility"
      ],
      size: 15, weight: 400, color: "ink"
    },
    {
      id: "B4", key: "space_online_fit", heading: "B4 · SPACE × ONLINE", y: 684, h: 200,
      lines: [
        "Offline — XX sqm of meeting, event and demonstration space for face-to-face trust",
        "Online — data middle platform and CRM, resource matching, SOP workbench, mini-program portal",
        "One loop — every in-person meeting is captured online; every online match can meet in space"
      ],
      size: 15, weight: 400, color: "ink"
    },
    {
      id: "B5", key: "join_process", heading: "B5 · HOW TO JOIN", y: 900, h: 150,
      lines: [
        "1  Submit an application via the contact channel below",
        "2  Profile review and alignment call (XX working days)",
        "3  Membership confirmation and portal onboarding",
        "4  First resource match within XX working days"
      ],
      size: 15, weight: 400, color: "ink"
    },
    {
      id: "B6", key: "contact_placeholder", heading: "B6 · CONTACT", y: 1066, h: 100,
      lines: [
        "Website: https://example.invalid    Email: contact@example.invalid",
        "Messaging ID: example_invalid    Address: XX, XX District, XX City"
      ],
      size: 14, weight: 400, color: "ink"
    }
  ],
  placeholders: [
    "XX member companies", "XX companies", "XX partner organizations", "XX industries",
    "XX peer companies", "XX curated resource matches per quarter",
    "XX sqm", "XX working days", "XX, XX District, XX City"
  ]
};

let FAM = "Arial";
let reportText = null;
let reportPage = null;

function hex(h){const x=h.replace("#","");return {r:parseInt(x.slice(0,2),16)/255,g:parseInt(x.slice(2,4),16)/255,b:parseInt(x.slice(4,6),16)/255};}
function ui(msg,type){try{figma.ui.postMessage({type:type||"log",msg});}catch(e){}}
function ensureReport(){
  if(reportPage) return;
  reportPage = figma.root.children.find(p=>p.name===SPEC.reportName) || figma.createPage();
  reportPage.name = SPEC.reportName;
}
function step(msg){
  ui(msg);
  try{
    ensureReport();
    if(!reportText){
      reportText = figma.createText();
      try{reportText.fontName={family:FAM,style:"Regular"};}catch(e){}
      reportText.fontSize=18; reportText.x=40; reportText.y=40;
      reportPage.appendChild(reportText);
    }
    reportText.characters=(reportText.characters||"")+"\n"+msg;
  }catch(e){SPEC.errors.push("report-step "+msg+": "+e);}
}
function err(msg){SPEC.errors.push(msg);step("ERR "+msg);ui(msg,"fail");}
function makeText(chars,size,weight,color){
  const t=figma.createText();
  try{t.fontName={family:FAM,style:weight>=700?"Bold":"Regular"};}catch(e){}
  t.fontSize=size; t.characters=chars;
  t.fills=[{type:"SOLID",color:hex(SPEC.colors[color]||"ink")}];
  return t;
}
function lineRect(w,h,color){
  const r=figma.createRectangle(); r.resize(w,h);
  r.fills=[{type:"SOLID",color:hex(SPEC.colors[color])}]; return r;
}

(async function build(){
  try{
    // font first (Inter/CJK fallback chain)
    for(const f of SPEC.fonts){
      try{
        await figma.loadFontAsync({family:f,style:"Regular"});
        await figma.loadFontAsync({family:f,style:"Bold"});
        FAM=f; break;
      }catch(e){}
    }
    ensureReport(); step("START v1 font="+FAM);

    const page = figma.root.children[0];
    for(const c of [...page.children]) c.remove();
    page.name = SPEC.pageName;
    step("cleanup done (nodes only)");

    // A4 frame at 4px/mm = 840x1188
    const frame = figma.createFrame();
    frame.name = "A4 One-Pager — External Introduction (fictional data)";
    frame.resize(SPEC.frame.w, SPEC.frame.h);
    frame.clipsContent = true;
    frame.fills = [{type:"SOLID",color:hex(SPEC.colors.paper)}];
    frame.x = 120; frame.y = 120;
    page.appendChild(frame);

    // header
    const kicker = makeText("MEMBERSHIP SPACE PLATFORM · EXTERNAL INTRODUCTION",11,700,"accent");
    kicker.x=SPEC.frame.m; kicker.y=52; frame.appendChild(kicker);
    const titleText = "Membership Space Platform";
    const title = makeText(titleText,34,700,"ink");
    if(title.width > SPEC.frame.w-2*SPEC.frame.m){
      const f = (SPEC.frame.w-2*SPEC.frame.m)/title.width;
      title.fontSize = Math.max(18, Math.floor(34*f));
    }
    title.x=SPEC.frame.m; title.y=76; frame.appendChild(title);
    const sub = makeText("External Introduction · From venue operator to industrial resource connection platform",15,400,"muted");
    sub.x=SPEC.frame.m; sub.y=122; frame.appendChild(sub);
    const hr = lineRect(SPEC.frame.w-2*SPEC.frame.m,2,"ink");
    hr.x=SPEC.frame.m; hr.y=148; frame.appendChild(hr);

    let textLayers=0;
    for(const blk of SPEC.blocks){
      const g = figma.createFrame();
      g.name = "BLOCK_"+blk.id+"_"+blk.key;
      g.resize(SPEC.frame.w-2*SPEC.frame.m, blk.h);
      g.fills = [{type:"SOLID",color:hex(SPEC.colors.paper)}];
      g.x = SPEC.frame.m; g.y = blk.y;
      g.clipsContent = true;
      const head = makeText(blk.heading,13,700,"accent");
      head.name = "BLOCK_"+blk.id+"_heading";
      head.x=0; head.y=0; g.appendChild(head); textLayers++;
      const rule = lineRect(g.width,1,"line"); rule.x=0; rule.y=22; g.appendChild(rule);
      let yy=30;
      for(const ln of blk.lines){
        const t=makeText(ln,blk.size,blk.weight,blk.color);
        t.name="BLOCK_"+blk.id+"_line_"+(textLayers+1);
        t.x=0; t.y=yy; g.appendChild(t); textLayers++;
        yy += blk.size*1.55;
      }
      frame.appendChild(g);
      step("block "+blk.id+" done lines="+blk.lines.length);
      await new Promise(r=>setTimeout(r,15));
    }

    // disclaimer footer
    const fr = lineRect(SPEC.frame.w-2*SPEC.frame.m,1,"line");
    fr.x=SPEC.frame.m; fr.y=1174; frame.appendChild(fr);
    const disc=makeText(SPEC.disclaimer,11,400,"muted");
    disc.name="BLOCK_disclaimer"; disc.x=SPEC.frame.m; disc.y=1180; frame.appendChild(disc); textLayers++;
    const tag=makeText("FICTIONAL DATA VERSION",11,700,"accent");
    tag.name="BLOCK_tag"; tag.x=SPEC.frame.w-SPEC.frame.m-210; tag.y=1180; frame.appendChild(tag); textLayers++;

    // set plugin data for machine check
    try{
      frame.setPluginData("block_ids",JSON.stringify(SPEC.blocks.map(b=>b.id)));
      frame.setPluginData("placeholders",JSON.stringify(SPEC.placeholders));
      frame.setPluginData("text_layers",String(textLayers));
      frame.setPluginData("editable_source","true");
    }catch(e){err("pluginData: "+e);}

    // append placeholder registry as text on report page (auditable)
    ensureReport();
    step("PLACEHOLDERS=" + SPEC.placeholders.length);
    for(const tok of SPEC.placeholders) step("TOK " + tok);

    figma.currentPage = page;
    const summary = "FINAL done, errors="+SPEC.errors.length+" blocks="+SPEC.blocks.length+" text_layers="+textLayers+" placeholders="+SPEC.placeholders.length;
    step(summary);
    ui({type:"done",payload:{errors:SPEC.errors,blocks:SPEC.blocks.length,textLayers,font:FAM,summary}},"done");
  }catch(e){
    err("FATAL "+((e&&e.stack)||e));
    step("FINAL WITH ERRORS, errors="+SPEC.errors.length);
    ui({type:"done",payload:{errors:SPEC.errors}},"done");
  }
  figma.closePlugin();
})();
