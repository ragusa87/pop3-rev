use pop3_ai_script::{RawScript, ast::{self,*}, field::*, token::*, interp::*};
use std::collections::*;
struct E{t:i32,attr:[i32;48],auto:bool,me:usize,my:[i32;6],blue:[i32;6],strong:bool,events:bool,rng:u32,rnd:i32,run:Vec<i32>,out:Vec<String>,spells:Vec<(i32,i32)>}
impl E{fn people(&self,p:usize)->i32{if p==self.me{self.my.iter().sum()}else if p==0{self.blue.iter().sum()}else{40}}}
fn c(a:&Arg)->i32{if let Arg::Field(Field::Const(v))=a{*v}else{-1}}
fn team(a:&Arg)->usize{match a{Arg::Team(t)|Arg::TeamWild(TeamWild::Team(t))=>match t{Team::Color(k)=>*k as usize,Team::Field(Field::Const(v))=>*v as usize,_=>9},_=>9}}
impl Env for E{
 fn int_var(&self,v:InternalVar)->i32{let i=v.0 as i32;let me=self.me;match i{
  0=>self.t,1=>self.people(me),2..=5=>self.people((i-2) as usize),
  6..=9=>if self.events{20}else{0},10=>30,11..=14|1048=>if self.strong{1_000_000}else{0},
  1000..=1047=>self.attr[(i-1000) as usize],
  1049..=1065|1242=>50_000,
  1066..=1081=>if self.strong{3}else{0},1082..=1097=>if self.blue[1]>0{3}else{0},1098..=1145=>2,
  1146..=1151=>self.my[(i-1146) as usize],1152..=1157=>self.blue[(i-1152) as usize],1158..=1175=>if (i-1158)/6+1==me as i32{self.my[((i-1158)%6) as usize]}else{8},
  1176..=1183=>if self.events{20}else{0},
  1184..=1200=>i-1184+1,1201..=1206=>i-1201+2,1207..=1217=>i-1207+1,1218..=1221=>i-1218+13,
  1222=>-1,1223=>-1,1224=>-1,1225=>7,
  1226|1227=>if self.strong{6}else{0},1228..=1235=>2,1236=>6,1237=>self.rnd,1238=>0,
  1243=>19,1244=>17,1245=>21,1246=>20,_=>0}}
 fn write_attr(&mut self,v:InternalVar,x:i32){self.attr[(v.0-1000) as usize]=x.clamp(0,255)}
 fn random_100(&mut self)->i32{self.rnd}
 fn do_call(&mut self,k:&Call)->Option<i32>{let a=&k.args;let ev=self.events;Some(match k.id.name(){
  "STATE_AUTO_ATTACK"=>{self.auto=a[0]==Arg::OnOff(true);return None}
  "ATTACK"=>{let t=self.t;self.run.retain(|x|t-x<1200);
    if !self.auto||self.run.len() as i32>=self.attr[25]{return Some(1)}
    self.run.push(t);
    let tt=match &a[2]{Arg::TargetType(x)=>format!("{x:?}"),_=>"?".into()};let vt=match &a[8]{Arg::AttackType(x)=>format!("{x:?}"),_=>"?".into()};
    self.out.push(format!("[{t},{},{},\"{tt}\",{},{},[{},{},{}],\"{vt}\",{:?}]",team(&a[0]),c(&a[1]),c(&a[3]),c(&a[4]),c(&a[5]),c(&a[6]),c(&a[7]),[self.attr[11],self.attr[12],self.attr[13],self.attr[16],self.attr[17],self.attr[19]]));0}
  "SPELL_ATTACK"=>{self.spells.push((self.t,c(&a[0])));return None}
  "COUNT_PEOPLE_IN_MARKER"=>{let who=team(&a[0]);if who==self.me{if self.strong{12}else{3}}else if ev{10}else{0}}
  "NAV_CHECK"|"IS_SHAMAN_AVAILABLE_FOR_ATTACK"|"HAS_HOUSE_INFO_BEEN_SHOWN"=>1,
  "GET_HEAD_TRIGGER_COUNT"=>if ev{0}else{1},
  "GET_HEIGHT_AT_POS"=>200,"IS_BUILDING_NEAR"=>ev as i32,
  "GET_SPELLS_CAST"|"I_HAVE_ONE_SHOT"|"GET_NUM_ONE_OFF_SPELLS"|"COUNT_ANGELS"|"HAS_TIMER_REACHED_ZERO"|"IS_PRISON_ON_LEVEL"|"IS_PLAYER_IN_WORLD_VIEW"=>0,
  _=>return None})}}
// what each ATTACK line waits on: data flow of the variables in the guards around it
fn tag(i:u16)->&'static str{match i{0=>"clock",1|1146..=1151=>"own people",1048=>"own mana",2=>"player people",1152..=1157=>"player people",1082..=1097=>"player buildings",1066..=1081=>"own buildings",1226|1227=>"own vehicles",1237=>"random",3..=5|1158..=1175=>"other people",6..=9|1176..=1183=>"kills",11..=14=>"mana other",1236=>"free",1000..=1047=>"attr",10=>"wild",_=>"const"}}
type S=BTreeSet<String>;
fn ft(x:&Field,v:&HashMap<u8,S>,o:&mut S){match x{Field::Internal(i)=>{let t=tag(i.0);if t!="const"{o.insert(t.into());}},Field::UserVar(u)=>{if let Some(s)=v.get(&u.0){o.extend(s.iter().cloned())}else{o.insert("stage".into());}},_=>{}}}
fn ct(c:&Cond,v:&HashMap<u8,S>,o:&mut S){match c{Cond::Cmp{a,b,..}=>{
   if let (Field::Internal(i),Field::Const(0))=(a,b){if i.0==0{return}} ft(a,v,o);ft(b,v,o)},Cond::And(a,b)|Cond::Or(a,b)=>{ct(a,v,o);ct(b,v,o)}}}
fn vars(b:&Block,v:&mut HashMap<u8,S>){for s in &b.0{match s{
 Stmt::Assign{dest:Field::UserVar(d),src,..}=>{let mut o=S::new();if let Field::Const(_)=src{o.insert("stage".into());}else{ft(src,v,&mut o);}v.entry(d.0).or_default().extend(o);}
 Stmt::AssignBinary{dest:Field::UserVar(d),a,b,..}=>{let mut o=S::new();ft(a,v,&mut o);ft(b,v,&mut o);v.entry(d.0).or_default().extend(o);}
 Stmt::Do(c)=>{if let Some(Arg::VarField(d))=c.args.last(){let n=c.id.name();if n!="SET_ATTACK_VARIABLE"{
   let t=if n=="COUNT_PEOPLE_IN_MARKER"{format!("near marker:{}",match &c.args[0]{Arg::TeamWild(TeamWild::Wild)=>"wild".into(),Arg::TeamWild(TeamWild::Team(Team::Color(k)))=>format!("{k:?}"),_=>"var".into()})}else{n.into()};
   v.entry(d.0).or_default().insert(t);}else{v.entry(d.0).or_default().insert("last attack".into());}}}
 Stmt::Every{block,..}=>vars(block,v),Stmt::If{then_,else_,..}=>{vars(then_,v);if let Some(e)=else_{vars(e,v)}},_=>{}}}}
fn sites(b:&Block,g:&S,v:&HashMap<u8,S>,o:&mut Vec<S>){for s in &b.0{match s{
 Stmt::Do(c)if c.id.name()=="ATTACK"=>o.push(g.clone()),
 Stmt::Every{block,..}=>sites(block,g,v,o),
 Stmt::If{cond,then_,else_}=>{let mut h=g.clone();ct(cond,v,&mut h);sites(then_,&h,v,o);if let Some(e)=else_{sites(e,&h,v,o)}},_=>{}}}}
fn needc(c:&Cond,o:&mut Vec<String>){match c{Cond::Cmp{op,a:Field::Internal(i),b:Field::Const(n)}=>{let d=match op{CmpOp::Gt=>1,CmpOp::Ge=>0,_=>return};if i.0==0&&*n==0{return}
  if matches!(i.0,0|1|2|1048|1146..=1157){o.push(format!("[\"{}\",{}]",i.name().unwrap(),n+d))}},Cond::And(a,b)=>{needc(a,o);needc(b,o)},_=>{}}}
fn needs(b:&Block,g:&Vec<String>,o:&mut Vec<String>){for s in &b.0{match s{
 Stmt::Do(c)if c.id.name()=="ATTACK"=>o.push(format!("[{}]",g.join(","))),
 Stmt::Every{block,..}=>needs(block,g,o),
 Stmt::If{cond,then_,else_}=>{let mut h=g.clone();needc(cond,&mut h);needs(then_,&h,o);if let Some(e)=else_{needs(e,g,o)}},_=>{}}}}
fn calls(b:&Block,o:&mut Vec<String>){for s in &b.0{match s{
 Stmt::Do(c)if c.id.name()=="ATTACK"=>{let n=|i:usize|match &c.args[i]{Arg::Field(Field::Const(v))=>v.to_string(),_=>"null".into()};
  let sp:Vec<String>=(5..8).filter_map(|i|match &c.args[i]{Arg::Field(Field::Internal(v)) if v.0!=1224=>Some(format!("{:?}",v.name().unwrap())),Arg::Field(Field::UserVar(_))=>Some("\"var\"".into()),_=>None}).collect();
  let tt=match &c.args[2]{Arg::TargetType(x)=>format!("{x:?}"),_=>"?".into()};let vt=match &c.args[8]{Arg::AttackType(x)=>format!("{x:?}"),_=>"?".into()};
  let md=match &c.args[3]{Arg::Field(Field::Internal(v))=>v.name().unwrap().into(),_=>String::new()};
  o.push(format!("[{},\"{tt}\",{},[{}],\"{vt}\",\"{md}\"]",n(1),n(4),sp.join(",")));}
 Stmt::Every{block,..}=>calls(block,o),Stmt::If{then_,else_,..}=>{calls(then_,o);if let Some(e)=else_{calls(e,o)}},_=>{}}}}
fn main(){let dir=std::env::args().nth(1).unwrap();let mut done=HashSet::new();
 for l in std::fs::read_to_string("tribes.txt").unwrap().lines(){let n:Vec<i32>=l.split(' ').map(|x|x.parse().unwrap()).collect();
  let (lv,tr,sc)=(n[0],n[1] as usize,n[2]);let s=ast::parse(&RawScript::parse(&std::fs::read(format!("{dir}/cpscr{sc:03}.dat")).unwrap()).unwrap()).unwrap();
  if done.insert((lv,sc)){let mut v=HashMap::new();for _ in 0..4{vars(&s.block,&mut v)}let mut o=vec![];sites(&s.block,&S::new(),&v,&mut o);
   let o:Vec<Vec<&String>>=o.iter().map(|s|s.iter().collect()).collect();let mut nd=vec![];needs(&s.block,&vec![],&mut nd);let mut k=vec![];calls(&s.block,&mut k);println!("{{\"needs\":[{}],\"calls\":[{}],\"kind\":\"sites\",\"lv\":{lv},\"sc\":{sc},\"sites\":{o:?}}}",nd.join(","),k.join(","));}
  let my:[i32;6]=n[4..10].try_into().unwrap();let bl:[i32;6]=n[10..16].try_into().unwrap();
  for (name,strong,blue,ev) in [("strong",true,[40,10,10,5,10,1],false),("events",true,[40,10,10,5,10,1],true),("weakplayer",true,bl,false),("frozen",false,[40,10,10,5,10,1],false),("late5",false,[40,10,10,5,10,1],false),("late10",false,[40,10,10,5,10,1],false),("late20",false,[40,10,10,5,10,1],false)]{for seed in 1..=3u32{
   let mut e=E{t:0,attr:[0;48],auto:false,me:tr,my:if strong{[30,25,15,8,15,1]}else{my},blue,strong,events:ev,rng:seed*7919,rnd:0,run:vec![],out:vec![],spells:vec![]};
   let mut ip=Interpreter::new();let mut a0=[0;48];let mut mx=[0;48];let mut last=0;let mut lastn=0;
   let late=match name{"late5"=>3600,"late10"=>7200,"late20"=>14400,_=>-1};for t in 0..43200{if t==late{e.strong=true;e.my=[30,25,15,8,15,1];}e.t=t;e.rng=e.rng.wrapping_mul(0x9E3D).wrapping_add(0x24DF).rotate_right(13);e.rnd=(e.rng>>8) as i32%100;
     ip.run_turn(t as u32,tr as u32,&s,&mut e);
     if e.out.len()>lastn{lastn=e.out.len();last=t}
     if last>0&&t-last==1200&&ip.user_vars[ip.attack_var as usize]==0&&ip.attack_var!=0{ip.user_vars[ip.attack_var as usize]=5}
     if t==1{a0=e.attr}for i in 0..48{mx[i]=mx[i].max(e.attr[i])}}
   println!("{{\"kind\":\"sim\",\"lv\":{lv},\"tr\":{tr},\"sc\":{sc},\"ally\":{},\"scen\":\"{name}\",\"seed\":{seed},\"a0\":{a0:?},\"mx\":{mx:?},\"end\":{:?},\"spells\":{},\"att\":[{}]}}",n[3],e.attr,e.spells.len(),e.out.join(","));
  }}}}
