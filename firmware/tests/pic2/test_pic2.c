#include "Inputs.h"
#include "Range.h"
#include <assert.h>
#include <stdio.h>
int main(void) {
    Pic2Inputs p; Pic2Range r; uint32_t t=0xfffffff0u;
    Pic2Inputs_Reset(&p,0x7f,0); /* Start held at power-on. */
    assert(Pic2Inputs_Update(&p,0x7f,100,true)==0);
    assert(Pic2Inputs_Update(&p,0xff,101,true)==0);
    assert(Pic2Inputs_Update(&p,0xff,121,true)==0);
    assert(Pic2Inputs_Update(&p,0x7f,130,true)==0);
    assert(Pic2Inputs_Update(&p,0xff,135,true)==0); /* bounce */
    assert(Pic2Inputs_Update(&p,0x7f,138,true)==0);
    assert(Pic2Inputs_Update(&p,0x7f,157,true)==0);
    assert(Pic2Inputs_Update(&p,0x7f,158,true)==0x80);
    assert(p.changed[7]==138);
    assert(Pic2Inputs_Update(&p,0x7f,1000,true)==0);
    Pic2Inputs_Reset(&p,0x7f,1001); assert(Pic2Inputs_Update(&p,0x7f,2000,true)==0);
    assert(Pic2Inputs_Update(&p,0xff,2001,false)==0);
    assert(Pic2Inputs_Update(&p,0xff,2022,true)==0);
    assert(Pic2Inputs_Update(&p,0xbf,2023,true)==0);
    assert(Pic2Inputs_Update(&p,0xbf,2043,true)==0); /* optional flip disabled */
    Pic2Inputs_Reset(&p,0xff,t); assert(!Pic2Inputs_Update(&p,0xff,t+21,true));
    assert(!Pic2Inputs_Update(&p,0xdf,t+22,true));
    assert(Pic2Inputs_Update(&p,0xdf,t+42,true)==0x20);
    Pic2Range_Init(&r,t); Pic2Range_Poll(&r,t,false); assert(r.trigger);
    Pic2Range_Poll(&r,t+239,false); assert(r.trigger);
    Pic2Range_Poll(&r,t+240,false); assert(!r.trigger);
    Pic2Range_Poll(&r,t+1000,true); Pic2Range_Poll(&r,t+24200,false);
    assert(r.sample_ready&&r.valid&&r.mm==198); /* 1160 us, ~199 mm */
    r.sample_ready=false; Pic2Range_Poll(&r,t+24200+1999999,false); assert(!r.trigger);
    Pic2Range_Poll(&r,t+24200+2000000,false); assert(r.trigger);
    uint32_t start=t+24200+2000000;
    Pic2Range_Poll(&r,start+240,false); Pic2Range_Poll(&r,start+600240,false);
    assert(r.sample_ready&&!r.valid&&!r.trigger);
    Pic2Range_Init(&r,0); Pic2Range_Poll(&r,0,true); assert(r.sample_ready&&!r.valid); /* stuck high */
    Pic2Range_Init(&r,0); Pic2Range_Poll(&r,0,false); Pic2Range_Poll(&r,240,false);
    Pic2Range_Poll(&r,500,true); Pic2Range_Poll(&r,600500,true); assert(!r.valid&&r.sample_ready);
    puts("pic2 tests: held startup/reset, release gating, bounce, edge timestamp, optional flip, timer wrap, trigger, range, stuck/missing echo passed");
    return 0;
}
