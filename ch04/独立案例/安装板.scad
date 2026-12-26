// 独立建模教学案例，尺寸毫米。OpenSCAD 中打开、渲染、导出STL。
difference() {
  cube([60,40,4]);
  for(x=[7,53]) for(y=[7,33])
    translate([x,y,-1]) cylinder(h=6,d=5,$fn=64);
}
