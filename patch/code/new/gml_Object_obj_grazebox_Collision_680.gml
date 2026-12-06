var grazedBox = id;
var tens_mult = tension_mult;
with (other)
{
    if (global.invc < 1)
    {
        if (variable_instance_exists(id, "grazed") || global.grazecount <= 0)
        {
            if (global.second_grazecount > 0)
            {
                scr_tensionheal(0.25 * tens_mult);
                with (grazedBox)
                {
                    if (grazetimer >= 0 && grazetimer < 4)
                    {
                        grazetimer = 3;
                    }
                    if (grazetimer < 2)
                    {
                        grazetimer = 2;
                    }
                }
            }
        }
        else if (global.grazecount > 0)
        {
            grazed = 1;
            scr_tensionheal(5 * tens_mult);
            with (obj_battlecontroller)
            {
                grazenoise = 1;
            }
            with (grazedBox)
            {
                grazetimer = 10;
            }
        }
    }
}
