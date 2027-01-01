// Removable keeper. Millimetres, outer face up. Transfer both lock
// holes with the actual arm at its empty stop and the 60 degree gauge.
// Axle at (0,0). Looking at the outer bush, mouth to the left.
$fn = 96;
t = -24.71;
function lock(a) = [-16*sin(a), -16*cos(a), 0];
module pin(d,z,h) {translate([0,0,z]) cylinder(d=d,h=h);}
module plate() {
    difference() {
        translate([-16,-20,0]) cube([30,40,2]);
        pin(10,-1,4);
        for (h=[8,16]) translate([0,h,0]) pin(4.5,-1,4);
        for (a=[t,t+60]) translate(lock(a)) pin(4.6,-1,4);
    }
}
color([0.65,0.83,0.92,0.6]) plate();
for (h=[8,16]) translate([0,h,0]) {
    color("SteelBlue") pin(4.5,-8,10);
    color("SlateGray") difference(){pin(6,-1,1); pin(4.5,-2,3);}
}
open = false;
translate(lock(open ? t+60 : t)) color("Orange") {
    pin(4.5,-15,17);
    pin(7,2,4);
}
