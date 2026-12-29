import * as T from "three";

import {
  backOffset,
  dialScale,
  pivots,
  registers,
  tachymeterAngle,
  tachymeterLabels,
  tachymeterTicks,
  tau,
} from "./mechanism";

function surface(size: number, paint: (c: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const c = canvas.getContext("2d")!;
  c.translate(size / 2, size / 2);
  paint(c);
  const t = new T.CanvasTexture(canvas);
  t.colorSpace = T.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

type Ink = CanvasRenderingContext2D;
function print(size: number, diameter: number, paint: (c: Ink) => void) {
  return surface(size, (c) => {
    c.scale(size / diameter, size / diameter);
    c.textAlign = "center";
    c.textBaseline = "middle";
    paint(c);
  });
}
function dot(c: Ink, x: number, y: number, r: number) {
  c.beginPath();
  c.arc(x, y, r, 0, tau);
  c.fill();
}
// Steel 310.30.42.50.01.004, straight-on catalogue view (Lepage 99601).
// The fixed lettering and digit outlines use quarter-pixel coordinates.
// Both registers are 170.25 photo pixels from the centre in this view.
const photoScale = 170.25 / 93.7;
const outlineScale = 1 / (4 * photoScale);
const signatureInk = [
  "M246 -846 241 -841 190 -741 187 -733 189 -729 202 -729 207 -733 214 -747 222 -752 274 -750 290 -730 302 -729 306 -733 260 -825 250 -843Z",
  "M-262 -841 -278 -833 -286 -825 -295 -813 -302 -785 -298 -765 -286 -745 -270 -732 -246 -725 -226 -727 -206 -737 -197 -745 -188 -757 -185 -765 -182 -781 -185 -805 -197 -825 -218 -840 -238 -844 -250 -844Z",
  "M-142 -841 -175 -737 -174 -729 -162 -728 -156 -733 -142 -781 -138 -788 -133 -785 -110 -731 -106 -729 -101 -733 -79 -785 -74 -787 -55 -733 -46 -728 -38 -729 -36 -737 -70 -839 -74 -842 -78 -837 -101 -781 -106 -776 -111 -781 -135 -837 -138 -841Z",
  "M-18 -841 -20 -837 -21 -829 -20 -733 -18 -730 -10 -728 46 -730 49 -737 46 -745 2 -746 -2 -749 -3 -753 -3 -769 2 -776 42 -778 47 -781 46 -792 42 -795 2 -795 -2 -797 -3 -809 -2 -821 2 -825 46 -827 49 -833 47 -841 42 -843 14 -843Z",
  "M106 -842 86 -830 73 -813 67 -789 70 -765 82 -745 98 -732 118 -726 142 -727 162 -737 174 -749 183 -765 187 -785 184 -789 178 -791 130 -790 127 -785 130 -774 158 -773 164 -769 163 -765 153 -753 142 -746 122 -743 106 -748 89 -765 85 -777 85 -797 94 -813 106 -823 122 -827 141 -825 162 -813 170 -817 172 -821 166 -830 142 -843 122 -845Z",
  "M-250 -825 -266 -819 -278 -805 -283 -793 -282 -777 -278 -764 -262 -748 -250 -743 -230 -744 -218 -750 -203 -765 -199 -777 -200 -797 -209 -813 -219 -821 -238 -826Z",
  "M242 -801 230 -773 234 -770 262 -771 264 -777 251 -801 246 -804Z",
  "M10 -694 4 -689 -18 -652 -22 -649 -38 -656 -50 -654 -60 -645 -79 -617 -90 -609 -106 -603 -118 -604 -118 -609 -87 -629 -82 -635 -82 -645 -90 -653 -110 -656 -126 -650 -135 -641 -146 -619 -170 -605 -182 -602 -190 -604 -190 -609 -162 -626 -152 -637 -153 -645 -162 -653 -182 -656 -198 -649 -207 -641 -218 -618 -242 -604 -246 -605 -247 -609 -230 -637 -230 -649 -238 -655 -254 -652 -266 -654 -282 -635 -310 -617 -310 -612 -298 -613 -295 -609 -318 -569 -318 -565 -314 -562 -303 -573 -273 -625 -265 -633 -246 -644 -241 -641 -241 -637 -254 -617 -258 -605 -254 -594 -246 -591 -214 -606 -193 -593 -182 -591 -170 -593 -142 -607 -126 -595 -110 -591 -102 -593 -78 -603 -62 -593 -54 -590 -22 -594 -10 -593 -1 -597 18 -629 42 -644 47 -641 47 -637 26 -601 26 -594 30 -593 36 -597 58 -633 78 -643 82 -643 83 -637 70 -613 68 -605 74 -593 82 -591 106 -603 126 -591 134 -591 146 -594 158 -592 174 -605 206 -638 214 -641 221 -633 223 -625 222 -617 218 -611 206 -603 194 -603 186 -606 182 -605 184 -597 198 -592 214 -595 230 -609 234 -610 240 -597 246 -592 254 -594 282 -608 298 -595 306 -593 330 -595 342 -599 354 -608 378 -641 382 -643 387 -641 392 -633 380 -609 381 -601 386 -594 398 -595 418 -606 423 -613 414 -615 394 -605 391 -609 404 -637 400 -645 390 -653 390 -665 386 -668 380 -665 353 -621 338 -609 314 -603 306 -605 305 -609 309 -613 334 -627 344 -637 344 -645 338 -651 330 -655 318 -657 306 -655 297 -649 286 -636 280 -621 261 -609 250 -606 248 -609 249 -613 273 -653 278 -659 294 -661 300 -665 298 -669 287 -673 287 -677 293 -689 290 -692 286 -692 272 -673 266 -670 254 -670 250 -667 250 -663 260 -657 261 -653 250 -635 238 -628 234 -629 223 -649 223 -653 229 -665 222 -668 162 -607 158 -607 157 -613 175 -645 177 -653 170 -654 162 -649 142 -656 134 -654 126 -648 106 -617 86 -604 82 -603 80 -605 81 -613 94 -637 96 -649 86 -656 78 -655 62 -649 54 -655 46 -656 22 -653 18 -649 -6 -614 -26 -603 -29 -605 -28 -613 13 -685 15 -689Z",
  "M-366 -685 -378 -682 -390 -673 -398 -661 -398 -645 -393 -637 -385 -629 -342 -614 -335 -605 -335 -597 -345 -585 -354 -581 -374 -577 -390 -579 -406 -584 -412 -589 -416 -597 -417 -613 -422 -614 -427 -609 -428 -605 -425 -589 -414 -576 -398 -569 -374 -566 -346 -571 -332 -581 -324 -597 -325 -609 -334 -621 -346 -628 -374 -636 -385 -645 -388 -653 -382 -665 -374 -670 -362 -674 -346 -676 -330 -674 -318 -671 -309 -665 -305 -649 -302 -645 -295 -649 -294 -657 -298 -668 -306 -676 -314 -681 -338 -687Z",
  "M-174 -645 -194 -639 -203 -625 -202 -619 -194 -620 -166 -637 -166 -641Z",
  "M-106 -645 -118 -642 -127 -633 -131 -625 -130 -618 -122 -620 -95 -637 -94 -641 -98 -644Z",
  "M146 -645 134 -640 122 -621 119 -613 126 -603 134 -602 140 -605 154 -629 155 -637Z",
  "M314 -645 306 -642 298 -636 293 -625 294 -620 298 -619 302 -621 329 -637 331 -641 328 -645Z",
  "M-46 -643 -59 -629 -65 -613 -62 -605 -54 -601 -44 -605 -33 -625 -30 -633 -34 -642 -38 -645Z",
  "M-418 -533 -423 -529 -421 -521 -420 -493 -423 -485 -421 -481 -412 -481 -410 -493 -378 -495 -370 -498 -364 -505 -363 -521 -374 -532 -386 -534Z",
  "M-346 -534 -349 -529 -347 -521 -347 -481 -336 -481 -335 -493 -330 -495 -306 -494 -296 -481 -285 -481 -285 -485 -293 -497 -288 -517 -295 -529 -310 -534Z",
  "M-258 -534 -268 -529 -272 -521 -273 -497 -268 -485 -262 -481 -250 -480 -218 -480 -210 -484 -205 -493 -204 -501 -205 -521 -210 -529 -218 -534Z",
  "M-186 -533 -188 -529 -186 -521 -186 -497 -188 -485 -186 -481 -178 -480 -174 -485 -176 -497 -174 -502 -146 -502 -141 -509 -146 -513 -174 -513 -176 -521 -170 -524 -138 -523 -134 -529 -138 -534Z",
  "M-114 -533 -118 -533 -119 -529 -116 -521 -115 -493 -118 -485 -115 -481 -65 -481 -64 -485 -66 -490 -102 -489 -106 -493 -106 -497 -102 -503 -70 -502 -66 -505 -65 -509 -70 -513 -102 -512 -106 -517 -102 -524 -66 -524 -63 -529 -66 -532Z",
  "M-26 -533 -42 -530 -46 -527 -48 -517 -47 -509 -38 -503 -6 -502 1 -497 0 -493 -10 -490 -30 -490 -46 -495 -48 -493 -48 -489 -38 -480 -10 -480 2 -482 11 -493 10 -501 6 -507 -6 -512 -34 -513 -38 -517 -37 -521 -30 -524 -10 -524 2 -519 8 -521 7 -525 -2 -532Z",
  "M38 -533 30 -530 25 -525 23 -517 26 -507 38 -503 66 -503 71 -501 72 -493 66 -490 46 -490 26 -495 23 -493 26 -485 34 -481 42 -480 70 -481 77 -485 83 -497 78 -507 70 -511 38 -513 34 -517 35 -521 42 -524 58 -524 74 -519 80 -521 78 -526 70 -532 62 -533Z",
  "M102 -534 99 -529 101 -493 99 -485 102 -480 110 -480 113 -485 111 -493 113 -529 110 -534Z",
  "M146 -534 136 -529 132 -521 130 -501 136 -485 146 -480 174 -480 186 -481 193 -485 197 -489 199 -501 198 -517 194 -528 182 -534Z",
  "M214 -534 216 -493 214 -485 217 -481 224 -481 227 -485 225 -493 226 -516 230 -516 262 -481 275 -481 278 -485 278 -533 270 -535 265 -533 267 -501 266 -498 262 -497 236 -525 230 -534Z",
  "M322 -534 291 -485 293 -481 302 -482 310 -494 342 -495 349 -493 354 -484 363 -481 366 -485 364 -489 338 -530 334 -534Z",
  "M386 -535 383 -533 382 -529 384 -521 384 -485 390 -481 422 -481 426 -485 425 -489 422 -490 398 -490 394 -493 394 -521 396 -529 394 -533Z",
  "M154 -525 146 -524 141 -517 140 -501 142 -493 146 -490 158 -489 178 -490 186 -492 190 -505 186 -522 178 -525Z",
  "M-410 -522 -411 -509 -406 -504 -382 -505 -378 -506 -374 -511 -373 -517 -378 -522 -406 -524Z",
  "M-334 -523 -336 -517 -336 -509 -334 -505 -306 -505 -300 -509 -299 -517 -306 -523Z",
  "M-258 -523 -262 -517 -261 -493 -258 -490 -242 -489 -226 -489 -216 -493 -215 -513 -218 -522 -226 -524Z",
  "M326 -522 317 -509 317 -505 322 -503 341 -505 333 -521 330 -523Z",
].join("");
const tachymetreInk = [
  "M198 -1882 196 -1877 198 -1870 230 -1866 234 -1861 227 -1805 234 -1799 240 -1801 249 -1861 254 -1863 282 -1859 286 -1861 288 -1865 286 -1870 282 -1872Z",
  "M322 -1865 283 -1797 290 -1791 294 -1792 302 -1803 310 -1805 350 -1798 355 -1793 358 -1780 370 -1781 359 -1857 350 -1861Z",
  "M330 -1851 313 -1821 318 -1816 346 -1811 350 -1813 352 -1817 347 -1845 342 -1849Z",
  "M410 -1841 394 -1829 386 -1817 384 -1809 384 -1789 388 -1777 394 -1772 407 -1773 398 -1785 394 -1801 400 -1817 410 -1828 422 -1832 438 -1831 448 -1825 458 -1813 465 -1813 468 -1817 461 -1829 446 -1841 426 -1845Z",
  "M490 -1829 485 -1821 466 -1757 474 -1751 478 -1753 486 -1777 490 -1779 494 -1778 534 -1766 536 -1761 529 -1737 534 -1735 542 -1737 561 -1801 559 -1809 554 -1811 550 -1809 542 -1784 538 -1779 506 -1787 492 -1793 499 -1821 498 -1825Z",
  "M574 -1804 573 -1797 589 -1753 581 -1721 590 -1719 593 -1721 603 -1745 648 -1777 646 -1781 634 -1782 602 -1762 598 -1765 586 -1798 582 -1802Z",
  "M454 -1777 429 -1765 442 -1763 446 -1760 450 -1761 459 -1769 458 -1773Z",
  "M662 -1774 658 -1769 633 -1705 638 -1699 645 -1701 662 -1745 666 -1747 669 -1741 675 -1701 682 -1695 689 -1697 722 -1723 726 -1723 727 -1717 709 -1673 718 -1668 747 -1733 747 -1741 734 -1746 730 -1745 694 -1716 690 -1714 686 -1716 679 -1765 674 -1770Z",
  "M798 -1753 795 -1749 797 -1745 814 -1725 818 -1722 827 -1725 826 -1729 806 -1752Z",
  "M770 -1730 766 -1725 737 -1661 746 -1655 750 -1656 754 -1652 757 -1653 751 -1657 751 -1661 758 -1677 762 -1681 766 -1681 806 -1662 812 -1665 813 -1669 810 -1673 768 -1693 769 -1701 778 -1714 825 -1693 831 -1697 831 -1701 826 -1705Z",
  "M842 -1696 838 -1693 838 -1687 869 -1669 841 -1613 842 -1608 850 -1605 882 -1661 890 -1660 914 -1647 918 -1649 920 -1653 918 -1658Z",
  "M934 -1647 894 -1581 902 -1575 906 -1577 918 -1597 922 -1598 942 -1587 948 -1581 949 -1549 954 -1543 959 -1545 960 -1573 962 -1576 978 -1579 986 -1585 991 -1593 992 -1605 986 -1616 977 -1625 938 -1647Z",
  "M938 -1631 929 -1617 928 -1609 962 -1588 970 -1587 978 -1593 981 -1597 981 -1605 974 -1614 946 -1631Z",
  "M1018 -1599 974 -1533 986 -1523 990 -1524 998 -1515 1002 -1516 1010 -1507 1014 -1507 1022 -1499 1026 -1499 1030 -1496 1032 -1497 1030 -1501 994 -1524 989 -1529 988 -1533 1002 -1553 1010 -1550 1042 -1529 1046 -1528 1050 -1532 1048 -1537 1013 -1561 1010 -1565 1014 -1573 1022 -1583 1066 -1555 1070 -1556 1074 -1561 1062 -1571Z",
].join("");
const registerDigits: Record<string, string> = {
  "0": "M10 -47 -30 -46 -42 -39 -45 -35 -48 -19 -48 25 -44 37 -34 45 -26 47 26 47 38 43 46 33 48 -27 45 -35 38 -44 26 -47ZM-26 -28 -29 -19 -29 5 -29 25 -26 28 22 29 26 29 30 25 30 -19 29 -27 18 -29Z",
  "1": "M-2 -45 -9 -41 -8 35 -6 42 2 45 6 44 9 39 8 -37 6 -43Z",
  "2": "M-34 -45 -42 -40 -48 -28 -48 -20 -42 -14 -32 -16 -26 -29 22 -29 24 -28 24 -24 -40 16 -48 28 -46 45 -42 47 -30 47 34 47 46 45 48 36 46 30 42 29 -10 29 -13 28 -15 24 43 -12 48 -24 48 -32 45 -40 38 -46 30 -47Z",
  "3": "M-31 -48 -39 -42 -47 -31 -47 -19 -43 -14 -33 -15 -27 -27 -23 -29 21 -29 27 -27 29 -23 29 -15 25 -13 -3 -11 -5 -7 -5 1 -4 5 1 8 26 9 29 13 29 25 25 29 -23 29 -29 25 -31 16 -35 14 -43 14 -47 17 -48 21 -47 29 -43 38 -35 45 -27 48 21 48 33 46 41 42 46 33 48 21 46 -3 47 -27 43 -39 33 -46 25 -48Z",
  "4": "M-5 -46 -9 -44 -43 12 -46 20 -41 26 15 28 20 44 23 47 31 46 35 42 38 28 44 24 46 16 45 12 39 8 36 4 35 -43 31 -46 27 -47ZM7 -29 3 -27 -1 -22 -16 4 -13 8 15 8 17 4 17 -24 15 -28Z",
  "6": "M-28 -47 -36 -45 -43 -39 -48 -27 -48 25 -46 33 -41 41 -32 47 -24 48 20 48 36 45 44 37 48 25 46 5 42 1 36 -5 28 -7 -24 -8 -28 -12 -30 -19 -28 -26 -24 -28 20 -28 26 -27 36 -18 40 -18 44 -19 47 -23 46 -31 42 -39 36 -46 28 -48ZM-24 14 -29 21 -28 25 -24 28 24 28 28 25 29 21 28 16 24 14Z",
  "9": "M-28 -48 -40 -42 -46 -31 -47 -11 -41 1 -36 6 -28 9 24 9 28 13 29 25 24 29 -24 29 -32 21 -44 19 -48 25 -45 37 -36 45 -28 48 24 48 36 46 45 37 48 29 48 -19 47 -31 43 -39 36 -46 28 -48ZM-24 -28 -28 -24 -29 -19 -28 -15 -24 -13 24 -13 28 -15 30 -19 29 -23 24 -28Z",
};
const bezelDigits: Record<string, string> = {
  "0": "M-6 -50 -18 -43 -24 -29 -24 31 -18 43 -14 46 2 51 15 47 24 35 24 -29 22 -37 14 -46 2 -51ZM-2 -38 -6 -37 -12 -29 -12 23 -8 35 2 38 10 34 13 27 13 -25 10 -33 5 -37Z",
  "1": "M-3 -51 -6 -45 -6 43 -3 50 1 51 5 48 6 43 5 -41 4 -49 1 -51Z",
  "2": "M-9 -50 -17 -44 -23 -35 -25 -23 -22 -19 -17 -19 -13 -22 -11 -31 -1 -39 3 -38 12 -31 12 -23 -21 15 -24 25 -25 45 -21 51 19 50 21 45 19 40 -9 39 -11 37 -12 29 -8 17 20 -11 24 -19 25 -31 19 -42 11 -48 3 -51Z",
  "3": "M-9 -50 -21 -40 -24 -33 -25 -25 -21 -19 -13 -20 -10 -33 -1 -39 6 -37 10 -33 13 -25 11 -23 7 -17 -4 -13 -6 -9 -3 -1 7 4 13 11 13 27 7 36 -1 38 -9 34 -13 19 -17 17 -21 17 -24 19 -25 27 -21 39 -17 44 -9 49 3 51 11 48 18 43 25 31 25 11 18 -9 24 -21 25 -29 20 -41 11 -48 3 -51Z",
  "4": "M-11 -50 -15 -46 -32 22 -27 25 -3 25 4 26 6 30 6 46 9 50 13 51 19 46 18 30 21 26 29 24 32 18 29 13 21 12 18 6 18 -46 13 -51ZM1 -38 -3 -37 -7 -30 -16 6 -15 10 -11 13 1 12 6 6 6 -34Z",
  "5": "M-21 -51 -25 -42 -24 -2 -21 2 -17 3 -1 -7 7 -5 12 2 13 26 10 34 3 39 -5 37 -17 26 -21 26 -24 30 -24 34 -13 47 -5 51 7 51 20 42 24 34 24 -2 19 -10 11 -17 -9 -21 -13 -30 -9 -37 21 -38 25 -42 25 -46 23 -50 19 -51Z",
  "6": "M-8 -53 -20 -47 -29 -32 -30 28 -25 40 -16 50 -8 53 4 54 16 50 27 36 30 16 28 0 16 -19 0 -23 -9 -20 -13 -24 -8 -33 0 -35 8 -32 16 -20 24 -21 29 -24 29 -28 25 -40 16 -49 4 -54ZM-8 -1 -12 8 -11 28 -4 34 4 34 12 26 12 5 8 -1 0 -2Z",
  "7": "M-21 -51 -25 -46 -25 -30 -24 -22 -21 -19 -17 -19 -13 -22 -13 -34 -9 -38 7 -38 12 -34 12 -22 -2 14 -9 43 -7 50 -1 51 3 46 10 14 23 -18 25 -46 23 -49 19 -51Z",
  "8": "M-8 -50 -17 -44 -24 -32 -24 -20 -20 -8 -24 4 -24 32 -21 40 -13 48 4 51 17 44 23 32 24 8 19 -8 24 -25 22 -36 12 -47 4 -51ZM-8 -36 -12 -32 -13 -24 -9 -16 0 -13 8 -16 13 -24 11 -32 4 -38ZM-4 -1 -12 4 -13 8 -13 28 -8 36 0 39 11 32 12 8 4 -1Z",
  "9": "M-8 -50 -16 -46 -24 -36 -27 -20 -26 0 -17 12 -8 17 0 19 12 17 14 20 14 28 9 36 0 39 -8 37 -14 28 -20 24 -24 24 -27 28 -24 36 -16 46 -8 50 4 51 16 46 26 32 27 -28 24 -36 12 -48 4 -51ZM-4 -38 -14 -28 -15 -8 -12 0 0 7 13 0 15 -8 15 -24 12 -32 8 -37Z",
};

// SWISS MADE follows the foot of the step, with a gap at six.
const originLetters: Record<string, string> = {
  S: "M5.1 -1.6Q5.1 -2.6 4 -2.6H1Q0 -2.6 0 -1.3T1.1 0H4Q5.1 0 5.1 1.3T4 2.6H1Q0 2.6 0 1.5",
  W: "M0 -2.8L1.5 2.6L3.2 -1L4.9 2.6L6.4 -2.8",
  I: "M0 -2.8V2.8",
  M: "M0 2.8V-2.6L3 1.5L6 -2.6V2.8",
  A: "M0 2.8L2.9 -2.6L5.8 2.8M1 1H4.8",
  D: "M0 -2.6H3Q5.2 -2.6 5.2 0T3 2.6H0Z",
  E: "M5 -2.6H0V2.6H5M0 0H4.4",
};
function chapter(c: Ink) {
  c.fillStyle = "#fafaf9";
  for (let i = 0; i < 180; i++) {
    if (i % 15 !== 0) {
      const minute = i % 3 === 0;
      const width = minute ? 1.75 : 1.65;
      c.fillRect(-width / 2, -203.7, width, minute ? 30.35 : 6.5);
    }
    c.rotate(tau / 180);
  }
  c.strokeStyle = "#fff";
  c.lineWidth = 1.02;
  c.lineJoin = "round";
  const starts = [
    -33.8, -27.25, -19.26, -17.65, -10.91, 4.4, 11.66, 18.62, 25.3,
  ];
  [..."SWISSMADE"].forEach((ch, i) => {
    c.save();
    c.rotate(-starts[i] / 208.1);
    c.translate(0, 208.1);
    c.stroke(new Path2D(originLetters[ch]));
    c.restore();
  });
}

function numberInk(
  c: Ink,
  n: number,
  font: Record<string, string>,
  x: number,
  y: number,
  advances: number[]
) {
  c.save();
  c.translate(x, y);
  c.scale(outlineScale, outlineScale);
  const chars = String(n);
  const widths = [...chars].map((ch) => advances[ch === "1" ? 0 : 1]);
  c.translate(-2 * widths.reduce((a, b) => a + b, 0), 0);
  for (let j = 0; j < chars.length; j++) {
    c.translate(2 * widths[j], 0);
    c.fill(new Path2D(font[chars[j]]), "evenodd");
    c.translate(2 * widths[j], 0);
  }
  c.restore();
}
const labelCenters: Record<number, readonly [number, number]> = {
  60: [0, -38.5],
  40: [-27.3, 18],
  20: [27.45, 18],
  30: [0, -35.1],
  10: [27.75, 14.6],
  12: [-0.8, -38.75],
  3: [39, 0],
  6: [0, 39],
  9: [-39, 0],
};
function counterPrint(c: Ink, marks: number, labels: readonly number[]) {
  c.fillStyle = "#0c0c0d";
  for (let i = 0; i < marks; i++) {
    const numbered = i % (marks / labels.length) === 0;
    const major = marks === 30 && i % 5 === 0;
    // At 10 and 20 minutes the marks are wide like the other five-minute
    // divisions, but only as long as an ordinary tick.
    const short = numbered && (marks !== 30 || i === 0);
    const w = short || major ? 1.54 : 1.02;
    const length = short ? 6.45 : major && !numbered ? 19 : 13.65;
    c.fillRect(-w / 2, -59.25, w, length);
    c.rotate(tau / marks);
  }
  for (const n of labels) {
    const [x, y] = marks === 30 && n === 20 ? [-22.65, 15] : labelCenters[n];
    numberInk(c, n, registerDigits, x, y, [12.1, 25.7]);
  }
}
function impression(c: Ink, outlines: string) {
  c.save();
  c.scale(outlineScale, outlineScale);
  c.fill(new Path2D(outlines), "evenodd");
  c.restore();
}
function signature(c: Ink) {
  c.fillStyle = "#fafaf7";
  impression(c, signatureInk);
}
function tachymeter(c: Ink) {
  c.fillStyle = "#fdfdf9";
  impression(c, tachymetreInk);
  for (const [speed, x, y] of tachymeterLabels) {
    numberInk(
      c,
      speed,
      bezelDigits,
      (x - 1101.4) / photoScale,
      (y - 982.25) / photoScale,
      [8.8, 15.75]
    );
  }
  // The 450 interval uses an unnumbered dot. The fine scale continues
  // through 95 with a stroke instead of an extra printed numeral.
  for (const value of [450, ...tachymeterLabels.map(([n]) => n)]) {
    const a = tachymeterAngle(value);
    dot(c, 246.1 * Math.sin(a), -246.1 * Math.cos(a), 1.94);
  }
  for (const value of tachymeterTicks) {
    c.save();
    c.rotate(tachymeterAngle(value));
    c.fillRect(
      -0.72,
      -(value > 100 ? 258 : value === 91 ? 251 : 254),
      1.44,
      value > 100 ? 12 : value === 91 ? 5.5 : 8.5
    );
    c.restore();
  }
}

export function decals(nodes: Record<string, T.Object3D>) {
  const add = (
    name: string,
    image: T.Texture,
    x: number,
    y: number,
    z: number,
    w: number,
    back = false
  ) => {
    const m = new T.Mesh(
      new T.PlaneGeometry(w, w),
      new T.MeshBasicMaterial({
        map: image,
        transparent: true,
        depthWrite: false,
        alphaTest: 0.1,
      })
    );
    // Exclude transparent printing from the light's depth pass.
    m.layers.set(1);
    if (back) m.rotation.y = Math.PI;
    m.position.set(x, y, z);
    nodes[name].add(m);
  };
  add("dial", print(1536, 325, signature), 0, 0, -3.659, 325 * dialScale, true);
  add("dial", print(3072, 424, chapter), 0, 0, -3.502, 424 * dialScale, true);
  for (const { axis, marks, labels } of registers) {
    add(
      "subplate",
      print(768, 126, (c) => counterPrint(c, marks, labels)),
      axis[0],
      axis[1],
      -3.322,
      126 * dialScale,
      true
    );
  }
  add(
    "bezel",
    print(3072, 548, tachymeter),
    0,
    0,
    -5.031,
    548 * dialScale,
    true
  );
  // Engraving sits on the same moving layer as the surface bearing it.
  function lettering(
    name: string,
    z: number,
    paint: (c: CanvasRenderingContext2D) => void
  ) {
    add(
      name,
      surface(2048, (c) => {
        c.scale(2.048, 2.048);
        c.translate(-500, -500);
        c.textAlign = "center";
        c.textBaseline = "middle";
        // Warm bevel and dark lip along the cut. Separate passes keep
        // the lit and shaded edges attached to the rotating bridge.
        const hue = c.createLinearGradient(140, 370, 434, 287);
        [
          "#b3823d",
          "#e7bc77",
          "#bd873c",
          "#e0b571",
          "#976024",
          "#dfad5b",
        ].forEach((color, i) => hue.addColorStop(i / 5, color));
        const engraving: [number, string | CanvasGradient][] = [
          [1.15, "#fff9ee"],
          [-0.86, "#5b4029"],
          [0, hue],
        ];
        for (const [offset, ink] of engraving) {
          c.save();
          c.translate(offset * 0.54, offset);
          c.fillStyle = ink;
          paint(c);
          c.restore();
        }
      }),
      0,
      0,
      z,
      27
    );
  }
  // DTK 16. The large letters have a low crossbar and splayed M.
  // Trace the cuts on this face so the widths and spacing are independent
  // of the installed fonts. The shared bevel passes supply their edges.
  lettering("works", 3.81, (c) => {
    c.strokeStyle = c.fillStyle;
    c.lineCap = "round";
    c.lineJoin = "round";
    c.lineWidth = 2.7;
    const cuts = [
      // Ω
      "M231 369L233 373H243V371A16 16 0 1 1 257 371V373H267L269 369",
      // OMEGA
      "M182 395A11.5 11.5 0 1 1 205 395A11.5 11.5 0 1 1 182 395Z",
      "M214 405L220 385L228 405L235 385L241 406",
      "M263 386H251V408H263M251 397H262",
      "M292 389A11.5 11.5 0 1 0 294 404V398H285",
      "M300 408L311 387L322 409M303 403H319",
      // 3861
      "M207 429C208 421 219 423 219 430Q219 435 213 436C224 436 222 450 213 450Q207 450 205 445",
      "M231 430A6 6 0 1 1 243 430A6 6 0 1 1 231 430ZM230 443A7 7 0 1 1 244 443A7 7 0 1 1 230 443Z",
      "M262 425L254.5 438.75A7.5 7.5 0 1 0 267.5 446.25A7.5 7.5 0 1 0 254.5 438.75M280 429L286 425V450",
    ];
    c.stroke(new Path2D(cuts.join("")));
    // MASTER CO-AXIAL follows the arc with tighter intervals at I and L.
    const letters: Record<string, string> = {
      M: "M-9 6L-6 -6L0 6L6 -6L9 6",
      A: "M-7 6L0 -6L7 6M-5 2H5",
      S: "M4 -4C3 -8 -5 -7 -4 -3C-4 1 4 -1 4 3C4 8 -4 8 -4.5 4.5",
      T: "M-5 -6H5M0 -6V6",
      E: "M4 -6H-4V6H4M-4 0H3",
      R: "M-4 6V-6H1C7 -6 7 1 1 1H-4M0 1L5 6",
      C: "M5 -4A6.5 6.5 0 1 0 5 4",
      O: "M-7 0A7 6.5 0 1 0 7 0A7 6.5 0 1 0 -7 0Z",
      "-": "M-3.5 1H3.5",
      X: "M-5 -6L5 6M5 -6L-5 6",
      I: "M0 -6V6",
      L: "M-4 -6V6H4",
    };
    const centers = [
      -3, 19, 35, 49, 64, 78, 101, 123, 139, 156, 175, 186, 199, 215,
    ];
    c.lineWidth = 1.8;
    [..."MASTERCO-AXIAL"].forEach((ch, i) => {
      const a = 2.9867 - centers[i] / 266;
      c.save();
      c.translate(617 + 264.8 * Math.cos(a), 213 + 264.8 * Math.sin(a));
      c.rotate(a - Math.PI / 2);
      c.stroke(new Path2D(letters[ch]));
      c.restore();
    });
  });
  lettering("balanceCock", 2.69, (c) => {
    // In the uncased view the word lies along the edge of the foot,
    // between the fixing and the corner of the cock.
    c.font = "600 15px Arial,sans-serif";
    c.save();
    c.translate(267, 78);
    c.rotate(-0.5);
    c.letterSpacing = "3.5px";
    c.fillText("SWISS", 0, 0);
    c.restore();
    // Serial visible in the steel .004 photograph, specific to that example.
    const serial = "A429143";
    c.font = "500 23px Arial,sans-serif";
    for (let i = 0; i < serial.length; i++) {
      const a = 2.889 - i * 0.109;
      c.save();
      c.translate(596 + 148 * Math.cos(a), 19 + 148 * Math.sin(a));
      c.rotate(a - Math.PI / 2);
      c.fillText(serial[i], 0, 0);
      c.restore();
    }
    c.font = "600 18px Arial,sans-serif";
    const text = "TWENTY SIX JEWELS (26)";
    for (let i = 0; i < text.length; i++) {
      const a = -1.49 + i * 0.0205;
      c.save();
      c.translate(162 + 666 * Math.cos(a), 794 + 666 * Math.sin(a));
      c.rotate(a + Math.PI / 2);
      c.fillText(text[i], 0, 0);
      c.restore();
    }
  });
  add(
    "rim",
    surface(2048, (c) => {
      c.textAlign = "center";
      c.textBaseline = "middle";
      // Six separate inscriptions between the six opening slots. All
      // letters face outwards, including those below the window.
      c.rotate(backOffset);
      c.font = "500 75px Arial,sans-serif";
      c.strokeStyle = "#141416";
      c.lineWidth = 1.42;
      c.fillStyle = "#111216";
      c.shadowColor = "#ffffffd4";
      c.shadowOffsetY = 2.2;
      [
        "THE FIRST WATCH",
        "WORN ON",
        "THE MOON",
        "CO - AXIAL",
        "MASTER",
        "CHRONOMETER",
      ].forEach((line, i) => {
        const width = c.measureText(line).width;
        const spacing = Math.min(
          5.6,
          (0.845 * 885 - width) / (line.length - 1)
        );
        let offset = -(width + spacing * (line.length - 1)) / 2;
        for (const ch of line) {
          const w = c.measureText(ch).width;
          c.save();
          c.rotate(((i - 1) * Math.PI) / 3 + (offset + w * 0.5) / 885);
          c.strokeText(ch, 0, -885);
          c.fillText(ch, 0, -885);
          c.restore();
          offset += w + spacing;
        }
      });
    }),
    0,
    0,
    4.472,
    36
  );
}

export const finishes = [
  "stripes",
  "pearls",
  "chrome",
  "ruby",
  "ivory",
  "gold",
  "brass",
  "dark",
  "steel",
  "black",
  "bezel",
  "polish",
  "lacquer",
  "white",
  "rhodium",
  "lume",
  "ceramic",
  "brushed",
  "mirror",
  "sapphire",
  "bushing",
  "slot",
];

// Fixed studio strips reflected in the beveled faces. Work in display colors
// here so the etched surface marks have predictable contrast at every zoom.
export function finish(
  source: T.MeshStandardMaterial,
  depth: T.DepthTexture,
  plates: T.Vector4,
  group: string,
  contact?: string,
  underside?: T.DepthTexture
) {
  const kind = source.name;
  const indicator =
    ["hour", "minute", "sweep"].includes(group) ||
    registers.some(({ id }) => id === group);
  const reflectiveDial =
    (group === "dial" && kind === "rhodium") ||
    (indicator && (kind === "rhodium" || kind === "chrome"));
  const deck = group === "bridge" || group === "centerBridge";
  return new T.ShaderMaterial({
    name: kind,
    transparent: kind === "sapphire",
    depthWrite: kind !== "sapphire",
    uniforms: {
      plates: { value: plates },
      pulse: { value: 0 },
      caseback: { value: group === "rim" },
      hairspring: { value: group === "spring" },
      crownRing: { value: group === "windingWheel" },
      recessed: { value: false },
      sectioned: { value: 0 },
      movement: {
        value: ![
          "rim",
          "caseBand",
          "frontGlass",
          "rearGlass",
          "dial",
          "subplate",
          "bezel",
          "crown",
          "upperPusher",
          "lowerPusher",
        ].includes(group),
      },
      finish: { value: finishes.indexOf(kind) },
      tint: { value: source.color.clone().convertLinearToSRGB() },
      highlight: { value: new T.Vector3() },
      shadow: { value: depth },
      ...(deck ? { underside: { value: underside } } : {}),
      shade: { value: 1 },
      occlusion: { value: 1 },
    },
    vertexShader: `
      varying vec3 local,world,n;
      varying vec2 stone;
      varying float face;
      ${deck ? "varying float down;" : ""}
      void main(){
        local=position;
        stone=2.*uv-1.;
        n=normalMatrix*normal;
        face=abs(normal.z);
        ${deck ? "down=-normal.z;" : ""}
        world=(modelMatrix*vec4(local,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }`,
    fragmentShader: `
      varying vec3 local,world,n;
      varying vec2 stone;
      varying float face;
      uniform sampler2D shadow;
      ${
        deck
          ? `
      varying float down;
      uniform sampler2D underside;
      // In the underside camera +x projects left. Only metal closer to
      // the camera than the floor can shield it from the studio lights.
      float wallShade(vec2 dir, float reach) {
        vec2 uv=.5+(local.xy+dir*reach)*vec2(-1.,1.)/28.;
        float height=local.z+1.-5.*texture2D(underside,uv).r;
        return smoothstep(.015,.035+reach*.68,height);
      }
      float floorLight() {
        float shade=0.;
        for(int i=0; i<8; ++i){
          float a=float(i)*.78539816;
          vec2 d=vec2(cos(a),sin(a));
          shade+=.51*wallShade(d,.105)+.32*wallShade(d,.235)+.17*wallShade(d,.44);
        }
        return max(.38,1.-shade*.141);
      }`
          : ""
      }
      uniform int finish;
      uniform bool crownRing;
      uniform bool movement,caseback,hairspring,recessed;
      uniform int sectioned;
      uniform vec3 tint,highlight;
      uniform vec4 plates;
      uniform float shade, occlusion,pulse;
      float band(float x){float v=clamp(1.-abs(x),0.,1.);return v*v;}
      float blocked(vec2 offset){
        float top=40.-texture2D(shadow,.5+world.xy/32.+offset).x*80.;
        return smoothstep(.02,.27,top-world.z);
      }
      // Directional hairlines fall below a pixel as the camera pulls back.
      float silk(float x) {
        float v=abs(dFdx(x))+abs(dFdy(x));
        return sin(x)*(1.-smoothstep(2.6,6.8,v));
      }
      vec3 rhodium(float a) {
        return vec3(a*.99,a,1.019*a);
      }
      void main(){
        // Hold a viewing window still as the nested tubes turn inside
        // it. The remaining sector includes the mesh with the minute wheel.
        if(sectioned>0 && world.x>0. && world.y>-.45*world.x) discard;
        if(sectioned==2 && length(world.xy)<1.3 && world.y>-.65) discard;
        vec3 N=normalize(n);
        vec3 R=reflect(vec3(0.,0.,-1.),N);
        // Broad softboxes reflect across the curved crystal. Normal incidence
        // stays clear enough to read the gears and dial lettering.
        if(finish==19){
          float edge=pow(1.-clamp(N.z,0.,1.),3.);
          float axis=R.x+.34*R.y+.028*world.x+.01*world.y;
          float boxes=.105*band((axis+.43)*4.)+.065*band((axis-.31)*5.)
            +.25*band((axis-.76)*14.)+.16*band((axis+.78)*12.);
          float rim=smoothstep(.956,1.,length(local.xy)/(local.z<0.?16.83:13.33));
          // Let the detached hands show through the front crystal.
          boxes*=1.-.51*plates.w;
          float alpha=.036+boxes+edge*.65+rim*.14;
          gl_FragColor=vec4(mix(vec3(.4,.47,.57),vec3(.82,.89,.94),min(1.,.26+boxes*6.+edge)),min(.78,alpha*(1.-.27*plates.w)));
          return;
        }
        float grain=fract(52.982*fract(dot(floor(local.xy*78.),vec2(.06711,.005837))))-.5;
        float u=R.x+.38*R.y+.031*(world.x+world.y*.46);
        float f=.27+.27*abs(N.z)+.35*band((u+.43)*2.)+.51*band((u-.24)*2.6);
        f+=.18*band((R.y-.32)*2.)+.07*grain;
        float rim=.8*band((u+.78)*10.)+.68*band((u-.65)*14.)+.5*band((R.y+.67)*7.);
        float radial=atan(local.y,local.x+.00001);
        if(finish==1){
          // A circular abrasive pass overlaps the preceding row. Keep
          // the partial arcs in movement space as the watch rotates.
          vec2 tile=local.xy*vec2(.79,1.04);
          vec2 d=vec2(0.);
          for(int j=-1;j<=1;j++){
            float row=floor(tile.y)+float(j);
            float offset=.5*mod(row,2.);
            vec2 c=vec2(floor(tile.x-offset+.70)+offset,row);
            vec2 q=(tile-c)*vec2(1.,.76);
            if(dot(q,q)<.49)d=q;
          }
          float r=length(d);
          float sheen=cos(2.*atan(d.y,d.x+.0001)+u*4.);
          // Service views show the overlapping circles in the balance well.
          // Leave the surrounding machined metal and walls smooth.
          float well=length(local.xy-vec2(${pivots.balance.join(",")}));
          float amount=(1.-smoothstep(5.12,5.55,well))*smoothstep(.60,.92,face);
          float circles=.136*sheen+.064*silk(99.*r)+.035*silk(163.*r);
          f=.94+.046*grain+amount*circles;
        }else if(finish==4){
          f=1.;
        }else if(!movement || finish==9){
          if(finish==2)f=.76*f+.44*abs(sin(u*6.));
          if(finish==8)f+=.13*sin(2.*radial);
          if(finish==11)f=.94+.18*sin(9.*u)+.125*cos(12.*u+R.y)+.036*grain+.021*silk(162.*(local.x*.56+local.y));
          float shine=.16*band((world.x+5.*R.x+2.9)*.15)+.175*band((world.x+9.*R.x-5.4)*.35);
          f+=shine-.04;
          float tilt=abs(N.z);
          f=mix(.14+.36*abs(sin(5.*u))+.54*band(2.*R.y-1.),f,smoothstep(.65,.98,tilt));
          rim+=1.07*band(5.*(R.x-.75*R.y-.54))*(1.-smoothstep(.85,.99,tilt));
        }
        float ao=0.;
        if(occlusion>.5){
          // A tight contact ring plus a wider penumbra toward the key.
          for(int j=0;j<8;j++){
            float a=float(j)*.785398+.33;
            vec2 d=vec2(cos(a),sin(a));
            ao+=.063*blocked(d*.0037)+.062*blocked(d*.0105+vec2(-.005,.008));
          }
        }
        vec3 rgb=tint*f+rim*mix(tint,vec3(1.),.38);
        if(finish==12 || finish==16){
          float reflection=band((world.x-.86*world.y-5.+R.y*25.)*.055);
          float tilt=1.-abs(N.z);
          float sky=smoothstep(4.,23.,world.x+world.y*.63+R.y*32.);
          float gloss=finish==16?.48*sky:.046*reflection;
          if(finish==12){
            float radius=length(local.xy);
            // The shoulder interrupts the reflection on the sunken track.
            float stepRadius=${(171 * dialScale).toFixed(4)};
            gloss+=.14*band(9.*(radius-stepRadius));
            if(radius>stepRadius)gloss+=.026+.25*sky;
          }
          rgb=tint+vec3(.97,.98,1.)*(gloss+.015+.32*tilt*tilt);
        }
        if(finish==13){
          rgb=tint*(.85+.105*abs(N.z))+.063*band((u+.1)*1.85);
          // The aperture casts a soft contact edge only with the black
          // plate seated. The exposed white plate is continuous.
          if(recessed && face>.9){
            float r=20.;
            ${registers.map(({ axis }) => `r=min(r,length(local.xy-vec2(${axis[0].toFixed(5)},${axis[1].toFixed(5)}))); `).join("\n")}
            rgb*=1.-.21*smoothstep(3.64,4.53,r);
          }
        }
        if(finish==15)rgb=tint*(.84+.15*abs(N.z));
        if(finish==14){
          rgb=tint*(.66+.28*abs(N.z)+.17*cos(8.*u))+.45*rim;
          if(!movement)rgb*=.89+.24*band(3.*(u+.36));
        }
        if(finish==17 && !movement){
          float across=abs(N.z)>.66?abs(local.x)+.25*abs(local.y):local.z;
          float hair=.026*silk(146.*across)+.024*silk(343.*across)+.064*grain;
          float s=.79+.08*abs(N.z)+.27*band((u+.42)*1.42)+.24*band((R.y-.3)*2.4)+.07*sin(4.*u);
          rgb=tint*(s+hair+.09*cos(.47*world.y));
        }
        if(finish==18){
          float sky=R.x+.47*R.y+.032*world.y+.014*world.x;
          float spec=.38+.25*cos(6.*sky)+.49*smoothstep(-.12,.14,sky)+.69*band((sky+.42)*3.)
          +.7*band((sky-.77)*7.)+.38*band((sky+.94)*14.);
          rgb=vec3(.055,.065,.085)+spec*vec3(.95,.968,1.)+.026*grain;
        }
        // The caseback has a broad, softly brushed annulus, with a
        // narrower, reflective shoulder visible down in the recesses.
        if(finish==10) {
          float light=.606+.091*cos(radial*2.+.91)+.081*sin(radial*5.+.32)
            +.135*band((u-.37)*4.)-.18*band((u+.42)*5.)
            -.305*band((radial-2.2+.3*R.x)*2.2)-.316*band((radial+2.31+.3*R.x)*2.);
          rgb=rhodium(mix(.27+.39*band(2.*R.y-.65),light,smoothstep(.76,.96,face))
            +.023*silk(length(local.xy)*134.)+.038*grain);
        }
        if(crownRing){
          // DTK 30. Darker than the plate, with a narrow highlight on
          // the tooth flanks. Keep the teaching highlights separate.
          float brush=.029*silk(length(local.xy)*153.)+.031*grain;
          // Separate the polished lip of the fixed hub from the
          // rotating teeth when seen from the underside in DTK 30.
          float faceLight=.408+.08*sin(2.*radial+u)+brush;
          if(finish==2)faceLight=.24+.08*cos(4.*u)+brush;
          if(finish==8)faceLight=.48+.062*sin(3.*u)+brush;
          rgb=rhodium(mix(.24+.51*band(3.*R.y),faceLight,smoothstep(.63,.94,face)));
        }
        if(caseback && finish==8){
          // All six flats are cut into one annulus. A third harmonic
          // of azimuth here made every other recess look black.
          rgb=rhodium(.27+.15*band(3.*R.x-.6)+.034*grain);
        }
        if(caseback && finish==2){
          float sky=R.x+.47*R.y+.032*local.y+.014*local.x;
          rgb=rhodium(.325+.16*cos(6.*sky)+.25*smoothstep(-.12,.14,sky)
            +.68*band((sky+.42)*3.)+.6*band((sky-.77)*7.)+.32*band((sky+.94)*14.));
        }
        if(movement && !crownRing && (finish<9 || finish==11 || finish==17 || finish==20)) {
          float topFace=smoothstep(.74,.974,face);
          float lo=.082+.033*cos(6.*R.x);
          float spec=lo+.88*band(2.73*(R.y-.63*R.x+.23))+.6*band(3.1*(R.x+.56))
            +.59*band(3.*(R.y+.69))+.44*band(1.87*(R.x+R.y-.95));
          float light=.743+.116*cos(4.42*u-.62)+.14*band((u+.29)*3.6)
            -.093*band((u+.145)*3.2)+.04*grain;
          float path=local.x*.605+local.y*.795;
          float grainLine=.018*silk(109.*path)+.023*silk(128.*path)+.016*silk(223.*path);
          vec3 metal=rhodium(light+grainLine-.035);
          if(finish==0) {
            // Côtes de Genève. Sweep a circular tool across each stripe
            // and leave a fine, bright line along its advancing edge.
            // Broad bridge pitch from the service frame at 5:40.
            float t=fract(${["bridge", "centerBridge"].includes(group) ? "(local.x-.68)/3.04" : "(local.x+1.84)*.354"});
            float arc=local.y-1.3*(t-.58)*(t-.58);
            float pattern=.061*silk(88.*arc)+.024*silk(172.*arc)+.044*grain;
            float wave=.11*(t-.52)+.026*cos(6.283*t+.32)-.05*band((t-.038)*19.);
            metal=rhodium(.786+.05*cos(u*5.1)+${["bridge", "centerBridge"].includes(group) ? ".65" : "1."}*(wave+pattern));
            ${
              group === "centerBridge"
                ? `
            // A faint interruption of the grain under the spring in
            // DTK 29. The bridge is flat across this boundary.
            vec2 neck=vec2(-3.29,-1.71);
            vec2 delta=local.xy-neck*clamp(dot(local.xy,neck)/dot(neck,neck),0.,1.);
            float fieldDistance=min(length(local.xy)-2.14,length(delta)-.85);
            float fade=1.-smoothstep(-.08,.08,fieldDistance);
            metal=mix(metal,rhodium(.786+.05*cos(u*5.1)+grainLine),.74*fade);
            if(local.z<2.10)metal=rhodium(.74+.07*cos(5.*u)+grainLine);`
                : ""
            }
          } else if(finish==2 || finish==11){
            float direction=finish==11?.9:-1.;
            float mirror=.68+.103*sin(9.*u+.5)+.079*cos(12.*u+R.y)
              +.121*band((u+.06)*5.)+.077*band((u+.32)*9.);
            if(finish==2)mirror=.648+.17*cos(9.*u)+.11*sin(12.*R.y);
            metal=rhodium(mirror+.021*grain+.015*silk((local.x*direction+.23*local.y)*153.));
          } else if(finish==5||finish==6||finish==20) {
            float gloss=.914+.089*cos(2.*radial-.43)+.063*band((u+.36)*3.);
            vec3 brass=finish==20?vec3(.79,.435,.263):finish==6?vec3(.973,.812,.56):vec3(.94,.715,.427);
            metal=brass*(gloss+.026*grain+.022*silk(length(local.xy)*109.))+.024;
            rgb=mix(vec3(.87,.64,.32)*spec,metal,topFace);
          } else if(finish==7)metal=rhodium(.22+.164*cos(5.*u)+.03*grain);
          else if(finish==8)metal=rhodium(.595+.13*cos(6.*u)+grainLine+.043*grain);
          // The dark brushed blade is visible over the pale centre at 5:40.
          else if(finish==17)metal=rhodium(${contact === "runnerSpring" ? ".40" : ".75"}+.115*sin(5.*u)+.052*cos(.36*world.y)
            +.093*band(3.*u+1.16)+grainLine+.063*grain);
          if(finish==1)rgb=mix(rhodium(spec),rhodium(f),topFace);
          if(finish!=1 && finish!=3 && finish!=4 && finish!=5 && finish!=6 && finish!=20)
            rgb=mix(rhodium(spec),metal,topFace);
          if(finish==3) {
            float radius=length(stone);
            float gleam=band(3.6*length(stone-vec2(-.28,.35)-.31*R.xy));
            float lightRing=.27+.47*band((radius-.68)*2.)+.13*stone.x-.3*stone.y;
            rgb=vec3(.205,.054,.154)+vec3(.349,.073,.196)*lightRing
                +vec3(.46,.29,.4)*gleam+.068*band(12.*(radius-.8))+.061*spec;
          }
        }
        // The walls in the stepped pockets reflect less of the
        // studio light. Use the actual face normal on either side.
        ${
          ["bridge", "centerBridge", "click", "clickSpring"].includes(group)
            ? `
        if(finish!=3 && finish!=20) {
          rgb*=mix(.41,1.,smoothstep(.09,.95,face));
          ${
            deck
              ? `
          if(down>.55 && local.z>1.055 && local.z<2.10)
            rgb*=floorLight()*mix(1.,.94,smoothstep(1.046,1.238,local.z));`
              : ""
          }
          ${group === "click" || group === "clickSpring" ? "if(finish!=11)rgb*=.72;" : ""}
        }`
            : ""
        }
        ${
          reflectiveDial
            ? `
        // The applied batons, hands and subdial caps reflect the same
        // studio strips. The luminous inlays remain diffuse.
        float strip=R.x+.46*R.y+.034*world.x+.017*world.y;
        float faceLight=.34+.086*cos(7.*strip)+.46*band((strip+.46)*4.)
          +.36*band((strip-.28)*4.)+.56*band((strip-.83)*8.);
        float bevelLight=.54+.43*band(2.5*(R.y+.41))+.37*band(3.*(R.x-.63));
        rgb=rhodium(mix(bevelLight,faceLight,smoothstep(.78,.98,face)));`
            : ""
        }
        // Keep the texture and relief legible when the reflected studio
        // strip passes across the top faces at oblique viewing angles.
        if(finish<=8 || finish==11) {
          float glare=smoothstep(.95,1.,face)*(1.-smoothstep(.85,.997,abs(N.z)));
          float peak=max(rgb.r,max(rgb.g,rgb.b));
          float excess=max(0.,peak-.79);
          rgb*=mix(1.,(.79+.20*excess/(.20+excess))/max(.79,peak),glare);
        }
        // DTK 21 and 23 show a bright floor between two shadows.
        // The solid flats define the opening. Shade only the recess.
        if(finish==21) {
          float edge=smoothstep(.047,.132,abs(stone.y));
          rgb=rhodium(mix(.62+.09*cos(6.*u),.17,edge)+.02*grain);
        }
        if(movement && finish==9)rgb+=vec3(.10,.092,.093);
        rgb*=1.-ao*.691;
        if(movement)rgb*=1.-.083*smoothstep(.10,.56,abs(R.x));
        if(!movement && !caseback && finish==17 && world.z>1.5)rgb*=.885;
        if(movement && occlusion>.5 && finish!=3 && finish!=9) {
          // A shallow drop in reflected light inside the exhibition opening.
          float r=length(world.xy);
          rgb*=(.711+.289*smoothstep(.11,3.05,world.z))
              *(1.-.30*smoothstep(11.18,13.66,r));
          if(hairspring)rgb=mix(rgb,vec3(.64,.625,.63),.86);
        }
        if(plates.w>0.) {
          vec3 studio=rgb;
          if(finish==5 || finish==6) {
            studio=rgb*vec3(1.08,1.035,.86)+vec3(.026,.021,.008);
          } else if(finish==17) {
            // Diffuse brushing next to the narrow strip on the mirror bevels.
            studio=rgb*vec3(.78,.815,.86)+.052*grain;
          } else if(finish==18 || finish==2 || finish==11) {
            studio=1.14*rgb-.06+.22*band(7.*(u+.26));
          }
          if(movement) {
            // Approximate the soft shadow of the three broad plates on
            // nearby faces. Unlike the assembled depth map, the light
            // returns as each gap opens, even when the camera orbits.
            vec3 dz=plates.xyz-world.z;
            float axial=dot(N,viewMatrix[2].xyz);
            vec3 facing=smoothstep(vec3(.5),vec3(3.),axial*dz);
            float blockedLight=dot(facing,1./(1.+.012*dz*dz));
            studio*=1.-.21*blockedLight*(1.-smoothstep(11.,16.,length(world.xy)));
          }
          rgb=mix(rgb,studio,plates.w);
        }
        rgb = mix(rgb,vec3(dot(rgb,vec3(.3,.6,.1)))*.68,1.-shade);
        gl_FragColor=vec4(mix(rgb+highlight,vec3(.19,.94,.80)*(.6+.5*f),pulse),1.);
      }`,
  });
}
