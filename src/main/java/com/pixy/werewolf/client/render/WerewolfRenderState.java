package com.pixy.werewolf.client.render;

import net.minecraft.client.render.entity.state.LivingEntityRenderState;

public class WerewolfRenderState extends LivingEntityRenderState {
    /** 0..1 progress of the current attack swing. */
    public float attack;
    /** 0..1 progress of the transformation animation (1 = finished). */
    public float transform = 1f;
    public boolean inAir;
    /** vertical speed in blocks/tick (positive = rising). */
    public float vy;
}
