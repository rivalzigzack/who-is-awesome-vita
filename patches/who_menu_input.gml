global.vitaNavClick = false;
var _mx = device_mouse_x_to_gui(0);
var _my = device_mouse_y_to_gui(0);
if (_mx != global.vitaLastMouseX || _my != global.vitaLastMouseY || device_mouse_check_button_pressed(0, mb_left))
    global.vitaPadMode = false;
global.vitaLastMouseX = _mx;
global.vitaLastMouseY = _my;
var _left = keyboard_check_pressed(vk_left);
var _right = keyboard_check_pressed(vk_right);
var _up = keyboard_check_pressed(vk_up);
var _down = keyboard_check_pressed(vk_down);
var _prev = keyboard_check_pressed(vk_pageup);
var _next = keyboard_check_pressed(vk_pagedown);
var _ok = keyboard_check_pressed(vk_enter);
var _back = keyboard_check_pressed(vk_escape);
if (_left || _right || _up || _down || _prev || _next || _ok || _back || keyboard_check_pressed(vk_tab))
    global.vitaPadMode = true;
if (global.vitaPadMode)
{
    var _context = "other";
    if (instance_exists(opt_settings)) _context = "settings";
    else if (room == hubroom) _context = "hub";
    else if (room == playroom && global.gamestatus == 0) _context = "hero";
    if (_context != global.vitaContext)
    {
        if (_context == "settings") global.vitaSettingsRow = 0;
        if (_context == "hub") { global.vitaHubTab = 4; global.vitaHubZone = 0; }
        if (_context == "hero") global.vitaHero = 0;
        global.vitaContext = _context;
    }
    var _guiW = display_get_gui_width();
    var _guiH = display_get_gui_height();
    if (_context == "settings")
    {
        global.vitaSettingsRow = (global.vitaSettingsRow + _down - _up + 4) mod 4;
        var _oldFont = draw_get_font();
        draw_set_font(global.tr_font2);
        var _fh = string_height("M");
        draw_set_font(_oldFont);
        global.vitaMenuX = _guiW / 2;
        global.vitaMenuY = 100 + 150 * (global.vitaSettingsRow + 1) + _fh / 2;
        global.vitaNavClick = _ok;
    }
    else if (_context == "hub")
    {
        if (_back)
        {
            if (global.hub_page == 0 && global.vitaHubTab == 0) room_goto(mainroom);
            else { global.vitaHubTab = 0; global.vitaHubZone = 0; global.vitaNavClick = true; }
        }
        if (_prev || _next)
        {
            global.vitaHubTab = (global.vitaHubTab + _next - _prev + 5) mod 5;
            global.vitaHubZone = 0;
            if (global.vitaHubTab < 4) global.vitaNavClick = true;
        }
        if (_up && (global.hub_page == 1 || global.hub_page == 2)) global.vitaHubZone = 1;
        if (_down) global.vitaHubZone = 0;
        if (global.vitaHubZone == 0)
        {
            if (_left || _right)
            {
                global.vitaHubTab = (global.vitaHubTab + _right - _left + 5) mod 5;
                if (global.vitaHubTab < 4) global.vitaNavClick = true;
            }
            with (opt_hub)
            {
                var _w = min(display_get_gui_width(), 1920);
                global.vitaMenuX = (display_get_gui_width() - _w) / 2 + this_bar_button_x[global.vitaHubTab] * _w;
            }
            global.vitaMenuY = _guiH - 35;
            if (_ok) global.vitaNavClick = true;
        }
        else
        {
            global.vitaMenuX = _guiW / 2;
            global.vitaMenuY = _guiH / 2 + 200;
            if (_left || _right)
            {
                var _w = min(_guiW, 1920);
                var _offset = 2 * sprite_get_width(s_gui_hub_arrow_icon);
                if (_left) global.vitaMenuX = (_guiW - _w) / 2 + _offset;
                if (_right) global.vitaMenuX = (_guiW + _w) / 2 - _offset;
                global.vitaMenuY = _guiH / 2;
                global.vitaNavClick = true;
            }
            if (_ok) global.vitaNavClick = true;
        }
    }
    else if (_context == "hero")
    {
        global.vitaHero = (global.vitaHero + _right - _left + _next - _prev + 4) mod 4;
        if (_back) room_goto(hubroom);
    }
}
