import { existsSync, readFileSync } from "node:fs";
const SLIDE_W = 1280;
const SLIDE_H = 720;
const INK = "#10253b";
const MUTED = "#4c657b";
const PALE = "#edf3f7";
const EDGE = "#d7e4eb";
const BLUE = "#1262b4";
const ORANGE = "#a94b09";
const GREEN = "#087b62";
const FONT = "Microsoft YaHei";
const NONE = {style:"solid",fill:"none",width:0};

const pub = (file) => "work/public_course_media/"+file;
const art = (file) => "work/m02_media/"+file;

const lessons = {
  2: ["这节课要看懂什么？", "学完以后，我给你一张陌生的驱动板照片，你能指出它从哪里取电、听谁的指令、把动力送到哪里。我们先从看得见的部件开始，最后一起回到整机图。"],
  3: ["什么是移动机器人底盘？", "左边机器人上面的机械臂负责作业，下面的平台负责承载和移动。沿着轮子往里找，会看到电机，还有给电池和控制板留出的安装位置。今天我们看的是下面这套移动平台。", "实物：Wikimedia Commons，Mecanum Wheel Robot with an Arm.jpg，https://commons.wikimedia.org/wiki/File:Mecanum_Wheel_Robot_with_an_Arm.jpg"],
  4: ["几种常见底盘有什么区别？", "左上是差速轮底盘，左右驱动轮速度不同就能改变方向。右上是阿克曼转向底盘，用前轮角度转弯。左下是履带式底盘，注意左右两条履带。最后看右下的麦克纳姆轮，它和前面几种车轮在外形上有什么区别？", "市售实物示例：ROBOTIS TurtleBot3 Burger、Hiwonder MentorPi A1、Pololu Zumo、goBILDA Strafer 四麦克纳姆轮底盘。"],
  5: ["认识麦克纳姆轮", "看这只轮外圈，有一圈斜着排列的小滚子。再到整车照片里找出四只轮子，观察它们的滚子方向。四只轮子为什么要这样装？这个问题留到麦克纳姆轮运动控制课。现在顺着一只轮子往里看，谁带动它转？", "轮组和底盘实物：goBILDA。"],
  6: ["底盘里有哪些硬件？", "先找右前轮。顺着轮轴找到电机，再沿电机线找到驱动板。往上看是发指令的控制器，旁边还有给系统供电的电池和电源模块。先熟悉大概位置，后面逐一认识。"],
  7: ["直流电机怎样产生转动？", "左边先看原理动图。线圈通电后在磁场里受力，带动转子，电刷和换向器让转动继续。再播放右边的教学电机实拍，请大家找出实际在转的部分和输出轴。下一页看输出轴怎样和减速机构配合。", "GIF：MichaelFrey，Wikimedia Commons，CC BY-SA 3.0，https://commons.wikimedia.org/wiki/File:Animation_einer_Gleichstrommaschine.gif\n视频：Rhetos，Gleichstrommotor.webm，Wikimedia Commons，CC BY-SA 4.0，https://commons.wikimedia.org/wiki/File:Gleichstrommotor.webm，转码为 MP4。"],
  8: ["为什么要加减速机构？", "底盘起步和带载时，需要合适的轮速和输出扭矩。减速箱把高速输入变成更低的输出转速，同时提高可用输出扭矩。动图是行星传动示例。看电机产品资料时，先找输出转速和减速比。", "照片：Pololu 4752。GIF：Laserlicht，Wikimedia Commons，CC0，https://commons.wikimedia.org/wiki/File:Planetary_Gear_Animation.gif"],
  9: ["为什么需要电机驱动器？", "先看动力输入、控制端、电机输出。控制器告诉它怎么动，电机驱动器负责把功率送到电机。等到换一块板，我们还可以沿用这三类端子来认。", "淘宝市售示例商品图：欣薇电子，DRV8833。"],
  10: ["编码器如何反馈转动？", "发出转动指令后，怎么知道轴真的转了？看右边，轴动起来，编码器就有了反馈，转得更快时脉冲更密。轮子打滑时，轴在转也可能只产生很少的车身位移。这些信息由谁来读？", "实物特写：Pololu 37D 编码器尾部，https://www.pololu.com/picture/view/0J6851。"],
  11: ["单片机在底盘里做什么？", "MCU 可以先接收动作指令，再读取编码器，然后按程序更新驱动信号。CPU 执行程序，Flash 存程序，RAM 存运行中的数据，外设负责与硬件交换信号。", "示例板：ST NUCLEO-F401RE，Visha World 产品图。"],
  12: ["认识市售 STM32 开发板", "先找运行程序的芯片，再看 USB 和两排引脚。可以用这类开发板做底盘控制，例如读编码器、更新驱动信号。接到哪个引脚要核对手上那块板对应的资料。", "板卡图：Visha World，STM32F401RE NUCLEO Development Board。"],
  13: ["认识市售 ESP32 开发板", "先看整块开发板，带天线的这一小块叫模组，芯片在模组里。开发板带来供电、USB 和引脚。用这类板子举例，可以接收上位机发来的动作指令。", "图：Espressif，ESP32-S3-DevKitC-1 v1.1 中文指南。"],
  14: ["底盘控制与通信的两种架构", "一块控制器可以同时收指令、读反馈和控制电机。也可以让通信模块负责收指令，把电机控制交给另一块板。现在看一个现象：如果控制板已经亮了，车轮还是没动，你会先想到什么？"],
  15: ["电压、电流与电阻", "看图上的两个测量点。电压描述两点间的电位差，电流描述单位时间通过支路的电荷量，电阻表示元件对电流的阻碍。记一下测量位置，下一页用它们计算功率。", "万用表实物照片：SparkFun Learn，How to Use a Multimeter。"],
  16: ["怎样读懂电功率？", "左边的电阻例子用来理解欧姆定律。右边是假设有一条直流供电支路测到 12 伏、2 安，输入功率是 24 瓦。以后看到一个功率数值，先看它对应哪个测量位置。"],
  17: ["正极、负极和 GND 怎么看？", "请从电源正端出发，顺着负载找回到电源负端的路线。开关一断，回路就断了。这个例子里把负端选为 0 伏参考点。回到整车，一块电池怎样给不同模块供电？"],
  18: ["怎样读机器人电池的铭牌？", "在铭牌上先找到标称电压和容量，再看放电标记。评估电池是否适合一个负载时，还要核对它的实际工作电压范围以及厂商给出的放电条件。下一页把电池能提供的电压与控制板需要的电压对应起来。", "照片：Spektrum，Smart 3S LiPo 产品图。"],
  19: ["LDO 与开关降压模块", "左右两种模块都先认输入、输出和地。比较时看输入电压范围、输出电压和负载电流。压差和负载电流较大时，也要考虑热量。接下来把电源模块放回底盘，看看它在两条供电支路中的哪一条。", "照片：ElectroDragon AMS1117 LDO，Pololu D24V50F5 产品标注图。"],
  20: ["控制板亮了，驱动器有电吗？", "灯亮说明亮灯相关的电路有供电。驱动器使用另一条动力支路，它的动力输入还要单独确认。照片用于指认部件。实际供电方式和电压请按对应模块资料核对。"],
  21: ["怎样识别硬件接口？", "先找驱动板供电标记，再找通往电机的输出，最后找控制器发指令的位置。照片上的 VM、GND、AIN 和 AO 是本示例的线索，含义对照对应板卡资料确认。编码器的线回到控制器，下一页把它放回整机图。", "淘宝商品图：优信电子 TB6612FNG。编码器实物：Pololu 37D。"],
  22: ["沿一只轮子读懂三条线路", "先在左图找到一个轮组。第一条是电池经驱动器给电机提供动力。第二条是上位机发指令，经底盘控制器到驱动器。第三条是电机轴转动由编码器感知，反馈送回控制器。请学生任选一条路径，说出它从哪里开始、到哪里结束。", "底盘实物示例：goBILDA Strafer。"],
  23: ["上电前，怎样检查线路？", "先断电，再核对极性、检查插接位置，最后确认线束固定并远离轮组的活动范围。遇到线的颜色和板上标记对不上，要用丝印与对应的模块资料核对。"],
  24: ["你能在照片上找出这些部件吗？", "请在三张实物照片里指出，哪个部件带动轮子，哪个部件反馈转动，哪块板给电机输出功率。答案依次是电机、编码器、驱动板。接下来我们拿两块外观不同的驱动板再认一次。"],
  25: ["换一块驱动板，你还能找到三类端子吗？", "先看左边，再看右边。接下来的录播到每一块板时，找出动力输入、控制端和电机输出。再记一项换板时需要查的参数，比如电源电压允许范围或符合工况的持续输出电流。", "淘宝公开商品图：优信电子 TB6612FNG，欣薇电子 DRV8833。"]
};

function at(left,top,width,height) { return {left,top,width,height}; }
function rect(slide, name, position, fill=PALE, stroke="none") {
  return slide.shapes.add({name,geometry:"rect",position,fill,line:{style:"solid",fill:stroke,width:stroke==="none"?0:1}});
}
function text(slide,name,value,position,opt={}) {
  const sh=slide.shapes.add({name,geometry:"textbox",position,fill:"none",line:NONE});
  sh.text=value;
  sh.text.style={fontSize:opt.size||"20pt",typeface:FONT,bold:opt.bold??true,
    color:opt.color||INK,alignment:opt.align||"left",verticalAlignment:"middle",
    insets:{left:0,top:0,right:0,bottom:0}};
  return sh;
}
function pic(slide,root,path,alt,position,fit="contain",crop) {
  const mime=path.endsWith(".gif")?"image/gif":path.endsWith(".png")?"image/png":"image/jpeg";
  return slide.images.add({blob:new Uint8Array(readFileSync(root+"/"+path)),contentType:mime,alt,fit,position,...(crop?{crop}:{})});
}
function caption(s,value,x,y,w) { text(s,value,value,at(x,y,w,37),{size:"18pt",align:"center"}); }
function setup(p,n) {
  const s=p.slides.add({width:SLIDE_W,height:SLIDE_H});
  rect(s,"背景",at(0,0,SLIDE_W,SLIDE_H),"#ffffff");
  rect(s,"章节标记",at(60,47,31,4),n<6?BLUE:n<15?GREEN:n<21?ORANGE:BLUE);
  text(s,"Title",lessons[n][0],at(60,61,1066,58),{size:"32pt"});
  text(s,"页码",String(n).padStart(2,"0"),at(1157,70,61,34),{size:"14pt",color:MUTED,align:"right"});
  const [,notes,source]=lessons[n];
  s.speakerNotes.text=source?notes+"\n\n图片来源\n"+source:notes;
  return s;
}
function photos(slide,root,items,{x=60,y=155,w=1160,h=481,gap=28,bg=true}={}) {
  const cell=(w-gap*(items.length-1))/items.length;
  for(const [i,[path,cap,alt,crop]] of items.entries()) {
    const xx=x+i*(cell+gap);
    if(bg) rect(slide,"图片底色",at(xx,y,cell,h-39),PALE);
    pic(slide,root,path,alt||cap,at(xx+10,y+6,cell-20,h-51),"contain",crop);
    if(cap) caption(slide,cap,xx,y+h-34,cell);
  }
}
function feature(slide,root,photo,hero,leftCaption,rightCaption,photoCrop) {
  photos(slide,root,[[photo,leftCaption,leftCaption,photoCrop]],{w:368,y:151,h:480,bg:false});
  rect(slide,"画面分隔线",at(442,164,1,435),EDGE);
  photos(slide,root,[[hero,rightCaption]],{x:462,w:754,y:151,h:480,bg:false});
}
const NO_FOOT={left:.039,top:.153,right:.039,bottom:.10};
const CUT_TITLE={left:0,top:.155,right:0,bottom:0};
function wide(slide,root,path,alt,crop=NO_FOOT) {
  pic(slide,root,path,alt,at(51,131,1178,536),"contain",crop);
}

function available(root,primary,fallback) {
  return existsSync(root+"/"+pub(primary))?pub(primary):pub(fallback);
}
function block(s,key,label,x,y,w,h,tint=PALE,color=INK) {
  const shape=rect(s,key,at(x,y,w,h),tint,EDGE);
  shape.text=label;
  shape.text.style={fontSize:"18pt",typeface:FONT,bold:true,color,alignment:"center",verticalAlignment:"middle",insets:0};
  return shape;
}
function wire(s,name,x,y,w,h,color=INK,style="solid",head=false) {
  const a=s.shapes.add({name,geometry:"connector",kind:"straight",position:at(x,y,w,h),
    line:{style,fill:color,width:3},...(head?{tail:{type:"triangle"}}:{})});
  a.bringToFront();
  return a;
}
function branch(s,root) {
  pic(s,root,pub("battery_alt_1.jpg"),"市售电池",at(65,226,245,220));
  caption(s,"电池与配电",70,446,236);
  const x=425;
  wire(s,"power-trunk",310,369,56,0,ORANGE);
  wire(s,"logic-vertical",366,255,0,114,ORANGE);
  wire(s,"logic-wire-1",366,255,x-366,0,ORANGE,"solid",true);
  wire(s,"logic-wire-2",615,255,191,0,ORANGE,"solid",true);
  text(s,"logic-title","逻辑供电",at(x,165,210,55),{color:ORANGE,size:"24pt"});
  block(s,"logic-converter","电源转换",x,221,190,68,"#fff1e3",ORANGE);
  wire(s,"motor-vertical",366,369,0,113,ORANGE);
  wire(s,"motor-wire",366,482,446,0,ORANGE,"solid",true);
  text(s,"motor-title","动力供电",at(x,425,220,43),{color:ORANGE,size:"24pt"});
  pic(s,root,pub("esp32_1.png"),"市售控制板",at(817,153,180,199));
  text(s,"logic-result","控制板指示灯亮",at(987,229,216,48),{color:GREEN,size:"19pt"});
  pic(s,root,pub("tao_l298_alt_4.jpg"),"市售 L298N 电机驱动器",at(814,385,182,193),"contain");
  text(s,"motor-result","动力输入待确认",at(988,456,220,50),{color:ORANGE,size:"19pt"});
  text(s,"示意图注","连接关系示意。供电电压按模块规格核对。",at(61,622,850,31),{size:"15pt",color:MUTED,bold:false});
}
function wheelPaths(s,root) {
  const x=508;
  pic(s,root,available(root,"mec_real.jpg","robot_arm_1.jpg"),"市售四麦克纳姆轮底盘",at(65,188,385,325));
  s.shapes.add({name:"示例轮组标记",geometry:"ellipse",position:at(322,198,66,54),fill:"none",line:{style:"solid",fill:BLUE,width:3.5}});
  text(s,"轮组","从一只轮组开始",at(72,536,365,49),{align:"center",size:"20pt"});
  for(const [idx,[key,head,labels,color,tint,style]] of [
    ["path-power","动力供电",["电池","电机驱动器","电机"],ORANGE,"#fff1e3","solid"],
    ["path-control","控制指令",["上位机","底盘控制器","电机驱动器"],BLUE,"#e8f3ff","dashed"],
    ["path-feedback","转动反馈",["电机轴","编码器","底盘控制器"],GREEN,"#e5f5ef","dotted"],
  ].entries()) {
    const y=145+idx*164;
    text(s,key+"-head",head,at(x,y,175,36),{size:"18pt",color});
    for(const [i,item] of labels.entries()) {
      block(s,key+"-"+i,item,x+i*243,y+49,177,62,tint,color);
      if(i<2) wire(s,key+"-wire-"+i,x+i*243+177,y+80,66,0,idx===2&&i===0?MUTED:color,idx===2&&i===0?"solid":style,true);
    }
  }
}
function controlLayouts(s) {
  for(const [i,[heading,stages]] of [
    ["单控制器",["指令来源","底盘控制器","驱动器与编码器"]],
    ["控制与通信分工",["指令来源","通信模块","底盘控制器","驱动器与编码器"]],
  ].entries()) {
    const x=95+i*585;
    text(s,heading,heading,at(x,145,495,51),{align:"center",size:"24pt",color:BLUE});
    for(const [j,stage] of stages.entries()) {
      const y=219+j*(i===0?134:104);
      block(s,heading+j,stage,x+104,y,284,56,j===0?PALE:"#e8f3ff");
      if(j<stages.length-1) wire(s,heading+"link"+j,x+246,y+56,0,i===0?78:48,BLUE,"solid",true);
    }
  }
}
function circuit(s,x,y,w,h,mode) {
  const mid=y+h/2;
  block(s,"circuit-source","直流电源",x,mid-32,143,64,"#fff1e3");
  block(s,"circuit-load","负载",x+w-147,mid-32,147,64,PALE);
  for(const [label,dx,dy,dw,dh] of [
    ["up",71,48,0,h/2-80],["top",71,48,w-143,0],["down",w-72,48,0,h/2-80],
    ["return-1",w-72,h/2+32,0,h/2-74],["return-2",71,h-42,w-143,0],["return-3",71,h/2+32,0,h/2-74],
  ]) wire(s,"circuit-"+label,x+dx,y+dy,dw,dh,ORANGE);
  text(s,"正极","＋",at(x+85,mid-84,48,50),{color:ORANGE});
  text(s,"负极","−",at(x+85,mid+34,48,40),{color:ORANGE});
  if(mode==="measure") {
    block(s,"电流表","A",x+w*.44,y+23,55,50,"#e8f3ff",BLUE);
    block(s,"电压表","V",x+w-234,mid-24,56,48,"#e8f3ff",BLUE);
    wire(s,"V-top",x+w-207,mid-67,0,43,BLUE);
    wire(s,"V-bottom",x+w-207,mid+24,0,43,BLUE);
    wire(s,"V-across-top",x+w-207,mid-67,135,0,BLUE);
    wire(s,"V-across-bottom",x+w-207,mid+67,135,0,BLUE);
  } else {
    text(s,"参考点","0 V 参考点",at(x+107,mid+38,154,41),{size:"19pt",color:MUTED});
  }
}

function addLesson(p,root,n) {
  const s=setup(p,n);
  switch(n) {
    case 2:
      photos(s,root,[[available(root,"mec_real.jpg","robot_arm_1.jpg"),"你能认出几个部件？"]],{y:136,h:510,gap:22,bg:false});
      break;
    case 3:
      photos(s,root,[[pub("robot_arm_1.jpg"),"承载设备"],[available(root,"mec_real.jpg","robot_arm_1.jpg"),"带动整车移动"]],{y:160,h:455,bg:false});
      break;
    case 4: {
      const examples=[[available(root,"diff_crop.jpg","diff_real.jpg"),"差速轮　左右轮速度差"],[available(root,"ack_crop.jpg","ack_real.jpg"),"阿克曼　前轮转向"],[pub("tracked_1.jpg"),"履带式　两侧履带"],[available(root,"mec_real.jpg","mecanum_1.jpg"),"麦克纳姆轮　倾斜滚子"]];
      for(let row=0;row<2;row++) photos(s,root,examples.slice(row*2,row*2+2),{y:129+row*267,h:253,gap:24,bg:false});
      break;
    }
    case 5:
      photos(s,root,[[available(root,"mecanum_single.jpg","mecanum_1.jpg"),"倾斜滚子"],[available(root,"mec_real.jpg","robot_arm_1.jpg"),"四个轮位"]],{y:139,h:500,bg:false});
      break;
    case 6:
      photos(s,root,[[available(root,"mec_real.jpg","robot_arm_1.jpg"),"四轮底盘"],[pub("gear_motor_1.jpg"),"驱动电机"],[pub("tao_drv_hoo_5.jpg"),"电机驱动器"],[pub("esp32_1.png"),"控制板示例"]],{y:177,h:407,bg:false,gap:10});
      break;
    case 7: {
      pic(s,root,pub("dc_motor_animation_1.gif"),"有刷直流电机原理 GIF，与用户提供的示意同款",at(70,154,450,400));
      caption(s,"换向原理",71,574,460);
      rect(s,"画面分隔线",at(550,164,1,421),EDGE);
      pic(s,root,available(root,"motor_poster.jpg","motor_1.jpg"),"真实教学直流电机视频封面",at(584,174,623,350),"cover");
      caption(s,existsSync(root+"/"+pub("motor_rhetos.mp4"))?"点击画面播放实拍":"教学电机实物",584,574,623);
      break;
    }
    case 8:
      feature(s,root,pub("gear_motor_1.jpg"),pub("gear_animation_1.gif"),"电机与减速箱","行星齿轮传动示例");
      break;
    case 9:
      photos(s,root,[[pub("tao_drv_hoo_5.jpg"),"市售板正面",undefined,{left:.15,top:.24,right:.15,bottom:.24}],[pub("tao_drv_hoo_3.jpg"),"背面端子",undefined,{left:.04,top:.16,right:.03,bottom:.05}]],{y:137,h:495,bg:false});
      break;
    case 10:
      feature(s,root,pub("encoder_1.jpg"),available(root,"encoder_wave.png","encoder_1.jpg"),"电机尾部编码器",existsSync(root+"/"+pub("encoder_wave.png"))?"编码器实测波形":"观察传感器与转轴");
      break;
    case 11: {
      pic(s,root,pub("stm32_vendor_1.jpg"),"带有 MCU 的市售 STM32 开发板",at(65,158,550,477));
      const a=[["CPU","执行程序"],["Flash","保存程序"],["RAM","保存运行数据"],["外设","交换信号"]];
      for(const [i,[term,cap]] of a.entries()) {
        const y=181+i*104; rect(s,term,at(667,y+16,5,49),GREEN);
        text(s,term,term,at(690,y,165,81),{size:"27pt"});
        text(s,cap,cap,at(841,y,366,81),{size:"23pt",bold:false,color:MUTED});
      }
      break;
    }
    case 12:
      photos(s,root,[[pub("stm32_vendor_1.jpg"),"整块开发板"],[pub("stm32_vendor_1.jpg"),"MCU 与排针","开发板芯片区局部图",{left:.23,top:.32,right:.22,bottom:.15}]],{h:473,bg:false});
      break;
    case 13:
      photos(s,root,[[pub("esp32_1.png"),"开发板"],[pub("esp32_2.png"),"板载模组与天线区"]],{h:473,bg:false});
      break;
    case 14:
      controlLayouts(s);
      break;
    case 15:
      photos(s,root,[[pub("meter_alt_1.jpg"),"万用表"]],{w:380,y:157,h:473,bg:false});
      circuit(s,497,168,610,399,"measure");
      caption(s,"V 电压　　A 电流　　Ω 电阻",497,581,610);
      break;
    case 16: {
      circuit(s,73,180,621,372,"measure");
      rect(s,"公式分隔线",at(753,169,1,407),EDGE);
      text(s,"欧姆定律","U = IR",at(794,170,373,92),{size:"35pt"});
      text(s,"功率公式","P = UI",at(794,264,373,95),{size:"35pt",color:ORANGE});
      text(s,"功率例题","12 V × 2 A = 24 W",at(794,389,422,97),{size:"25pt"});
      break;
    }
    case 17:
      circuit(s,118,149,615,390,"return");
      photos(s,root,[[pub("buck_1.jpg"),"端子实物"]],{x:797,y:197,w:387,h:360,bg:false});
      break;
    case 18:
      photos(s,root,[[pub("battery_alt_1.jpg"),"电池外观"],[pub("battery_alt_1.jpg"),"标称电压、容量、放电规格","放大的电池铭牌",{left:.33,top:.31,right:.16,bottom:.34}]],{h:473,bg:false});
      break;
    case 19:
      photos(s,root,[[pub("ldo_1.jpg"),"LDO 模块"],[pub("buck_1.jpg"),"开关降压模块"]],{y:143,h:488,bg:false});
      break;
    case 20:
      branch(s,root);
      break;
    case 21: {
      photos(s,root,[[pub("tao_tb_6.jpg"),"驱动板端子","TB6612FNG 丝印",{left:.235,top:.235,right:.23,bottom:.23}],[available(root,"encoder_connector.png","encoder_1.jpg"),"编码器线束"]],{y:150,h:410,bg:false});
      text(s,"端子类型","动力输入     控制端     电机输出",at(60,597,720,43),{size:"21pt",color:BLUE,align:"center"});
      break;
    }
    case 22:
      wheelPaths(s,root);
      break;
    case 23:
      photos(s,root,[[pub("battery_alt_1.jpg"),"核对正负端"],[available(root,"encoder_connector.png","encoder_1.jpg"),"确认插接"],[available(root,"mec_real.jpg","robot_arm_1.jpg"),"确认线束远离轮组"]],{h:478,bg:false});
      break;
    case 24: {
      photos(s,root,[[pub("gear_motor_1.jpg"),"谁带动轮子？"],[pub("encoder_1.jpg"),"谁反馈转动？"],[pub("tao_drv_hoo_5.jpg"),"谁输出功率？"]],{y:152,h:470,bg:false});
      break;
    }
    case 25:
      photos(s,root,[[pub("tao_tb_6.jpg"),"TB6612FNG",undefined,{left:.23,top:.23,right:.23,bottom:.23}],[pub("tao_drv_hoo_3.jpg"),"DRV8833",undefined,{left:.03,top:.15,right:.03,bottom:.04}]],{y:142,h:456,w:822,bg:false,gap:18});
      for(const [i,label] of ["动力输入","控制端","电机输出"].entries()) {
        text(s,label,label,at(941,240+i*92,251,63),{size:"25pt",color:i===1?BLUE:ORANGE});
      }
      break;
    default:
      throw new Error("Unknown slide "+n);
  }
  return s;
}

export async function buildBatch({presentation,input}) {
  const {root,start,end}=input;
  if(presentation.slides.items.length!==start-1) {
    throw new Error("Expected "+(start-1)+" slides before this batch, got "+presentation.slides.items.length);
  }
  for(let n=start;n<=end;n++) addLesson(presentation,root,n);
  return {slides:presentation.slides.items.length,start,end};
}

export function buildCover(p,root) {
  const s=p.slides.add({width:SLIDE_W,height:SLIDE_H});
  s.background.fill=INK;
  text(s,"Title","底盘硬件与电气控制架构",at(78,275,1124,158),{size:"44pt",color:"#ffffff",align:"center"});
  s.speakerNotes.text="各位同学，今天我们一起认识一台机器人的底盘。先从轮子出发，看看车上有哪些部件，它们各做什么。";
  return s;
}
