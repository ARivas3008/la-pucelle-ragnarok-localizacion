.set noreorder
.set noat
.text
.globl avance
avance:
    sltiu $t1,$s1,0x80
    bnez $t1, ascii
    nop
    addiu $t2,$zero,0x81
    beq $s1,$t2, wide81
    nop
    addiu $t2,$zero,0x82
    beq $s1,$t2, wide82
    nop
    addiu $t2,$zero,0xf0
    beq $s1,$t2, widef0
    nop
    b original
    nop
ascii:
    move $t1,$s1
    b lookup
    move $t0,$zero
wide81:
    move $t1,$s0
    b lookup
    addiu $t0,$zero,256
wide82:
    move $t1,$s0
    b lookup
    addiu $t0,$zero,512
widef0:
    move $t1,$s0
    addiu $t0,$zero,768
lookup:
    lui $t2,0x08bc
    addiu $t2,$t2,-0x3800
    addu $t0,$t0,$t2
    addu $t0,$t0,$t1
    lbu $t3,0($t0)
    beqz $t3,original
    nop
    mtc1 $t3,$f0
    cvt.s.w $f0,$f0
    lui $t1,0x4170
    mtc1 $t1,$f2
    div.s $f2,$f22,$f2
    mul.s $f0,$f0,$f2
    trunc.w.s $f0,$f0
    mfc1 $s6,$f0
    bgtz $s6,original
    nop
    addiu $s6,$zero,1
original:
    j 0x0885c10c
    addu $s5,$s5,$s6
