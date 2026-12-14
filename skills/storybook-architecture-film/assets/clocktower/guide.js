function buildGuide(){
const details=[
 [loft,[.935,5.71,.42],1,235,'观星阁'],
 [salon,[-1.25,3.81,-.71],-1,402,'藏书室'],
 [hall,[.15,1.88,.02],1,645,'水晶舞厅'],
 [foot,[-.57,.64,.93],-1,739,'地下河道']
];
const find=name=>parts.find(p=>p.node.name===name).node;
const assemblies=[
 [jewel,[1.054,14.124,-.43],1,128,'金牡丹'],
 [westSpire,[-3.485,10.09,-1.42],-1,219,'铜绿穹顶'],
 [peak,[1.36,9.41,-.1],1,326,'八角主塔'],
 [find('西翼屋盖'),[-3.05,6.01,.165],-1,436,'法式斜顶'],
 [find('东翼屋盖'),[3.05,6.89,-1.08],1,564,'东翼穹楼'],
 [facade,[.024,2.24,2.854],-1,816,'拱门与双塔'],
 [garden,[.01,.37,5.912],1,928,'花园石桥']
];

 return {
  rooms: details, parts: assemblies,
  glint: [jewel,[1.054,14.198,-.434]],
  stagger: new Map([[jewel,-.18],[peak,-.105],[base,.09],[garden,.1]])
 };
}
