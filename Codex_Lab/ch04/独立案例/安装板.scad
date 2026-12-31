$fn = 96;

difference() {
    translate([-30, -20, 0])
        cube([60, 40, 4]);
    for (x = [-23, 23], y = [-13, 13])
        translate([x, y, -1])
            cylinder(h = 6, d = 5);
}
