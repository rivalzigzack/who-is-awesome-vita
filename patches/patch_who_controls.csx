using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;
using UndertaleModLib;
using UndertaleModLib.Compiler;
using UndertaleModLib.Decompiler;
using Underanalyzer.Decompiler;
EnsureDataLoaded();
var context=new GlobalDecompileContext(Data);
string Read(string n)=>new DecompileContext(context,Data.Code.ByName(n),new DecompileSettings{UseSemicolon=true}).DecompileToString();
string Once(string text, string before, string after)
{
    int at = text.IndexOf(before, StringComparison.Ordinal);
    if (at < 0 || text.IndexOf(before, at + before.Length, StringComparison.Ordinal) >= 0)
        throw new Exception("Unexpected patch match: " + before);
    return text.Substring(0, at) + after + text.Substring(at + before.Length);
}
string RemoveBlocks(string text, string header, bool unwrap)
{
    while (true)
    {
        int start = text.IndexOf(header, StringComparison.Ordinal);
        if (start < 0)
            break;
        int open = text.IndexOf('{', start), depth = 1, end = open + 1;
        for (; end < text.Length && depth > 0; end++)
        {
            if (text[end] == '{')
                depth++;
            if (text[end] == '}')
                depth--;
        }
        if (depth != 0)
            throw new Exception("Unbalanced settings block");
        string body = unwrap ? text.Substring(open + 1, end - open - 2) : "";
        text = text.Substring(0, start) + body + text.Substring(end);
    }
    return text;
}
string Click(string text,bool pausedGuard){
 foreach(var pair in new[]{new[]{"device_mouse_check_button_pressed(0, mb_left)","keyboard_check_pressed(vk_enter)"},new[]{"device_mouse_check_button_released(0, mb_left)","keyboard_check_released(vk_enter)"},new[]{"device_mouse_check_button(0, mb_left)","keyboard_check(vk_enter)"}})
  text=text.Replace(pair[0],"("+pair[0]+" || ("+pair[1]+(pausedGuard?" && global.gamepause == 0":"")+"))");
 return text;
}
string Gui(string text){
 text=text.Replace("device_mouse_x_to_gui(0)","(global.vitaPadMode ? global.vitaMenuX : device_mouse_x_to_gui(0))").Replace("device_mouse_y_to_gui(0)","(global.vitaPadMode ? global.vitaMenuY : device_mouse_y_to_gui(0))");
 return text.Replace("device_mouse_check_button_pressed(0, mb_left)","(device_mouse_check_button_pressed(0, mb_left) || global.vitaNavClick)");
}
var edits=new Dictionary<string,string>();
edits["gml_Object_init_Create_0"]=Read("gml_Object_init_Create_0")+@"
global.vitaPadMode = false;
global.vitaNavClick = false;
global.vitaMenuX = 0;
global.vitaMenuY = 0;
global.vitaLastMouseX = device_mouse_x_to_gui(0);
global.vitaLastMouseY = device_mouse_y_to_gui(0);
global.vitaHubTab = 4;
global.vitaHubZone = 0;
global.vitaHero = 0;
global.vitaSettingsRow = 0;
global.vitaContext = ""other"";
";
edits["gml_Object_opt_delta_time_Step_0"]=Read("gml_Object_opt_delta_time_Step_0")+"\n"+File.ReadAllText("patches/who_menu_input.gml");
edits["gml_Object_opt_mainmenu_Step_0"]=Click(Read("gml_Object_opt_mainmenu_Step_0"),false);
string settings=Read("gml_Object_opt_settings_Draw_64");
settings=RemoveBlocks(settings,"if (global.iosandroid == 0)",false);
settings=RemoveBlocks(settings,"if (global.iosandroid == 1)",true);
if(settings.Contains("window_get_fullscreen") || settings.Contains("this_trigger_number = 4;"))throw new Exception("Fullscreen option remains");
edits["gml_Object_opt_settings_Draw_64"]=Gui(settings);
string actions=Read("gml_Object_opt_settings_Other_10");
int fullscreen=actions.IndexOf("    case 4:",StringComparison.Ordinal),exit=actions.IndexOf("    case 5:",StringComparison.Ordinal);
if(fullscreen<0||exit<fullscreen)throw new Exception("Missing fullscreen action");
actions=actions.Remove(fullscreen,exit-fullscreen);
edits["gml_Object_opt_settings_Other_10"]=actions;
foreach(string n in new[]{"gml_Object_opt_hub_Draw_64","gml_Object_opt_control_Draw_64"}) {
 string draw=Read(n);
 draw=draw.Replace("keyboard_check_pressed(vk_escape)","(keyboard_check_pressed(vk_tab) || (keyboard_check_pressed(vk_escape) && global.gamepause == 1))");
 edits[n]=Gui(draw);
}
string control=Click(Read("gml_Object_opt_control_Step_1"),true);
string pick="var obj = instance_position(device_mouse_x(0), device_mouse_y(0), obj_hero_parent);";
control=Once(control,pick,pick+@"
    if (global.vitaPadMode)
    {
        switch (global.vitaHero)
        {
            case 0: obj = instance_find(obj_hero_reaper, 0); break;
            case 1: obj = instance_find(obj_hero_vladimir, 0); break;
            case 2: obj = instance_find(obj_hero_knight, 0); break;
            case 3: obj = instance_find(obj_hero_gundone, 0); break;
        }
    }
");
edits["gml_Object_opt_control_Step_1"]=control;
foreach(var c in Data.Code.ToArray()) {
 string n=c.Name.Content;
 if(c.ParentEntry!=null)continue;
 if(n.StartsWith("gml_Object_trigger_game",StringComparison.Ordinal)||n=="gml_Object_opt_results_Step_0") {
  string before=Read(n),after=Click(before,true);if(before!=after)edits[n]=after;
 }
}
var imports=new CodeImportGroup(Data){AutoCreateAssets=false};foreach(var e in edits)imports.QueueReplace(e.Key,e.Value);
var result=imports.Import();if(!result.Successful)throw new Exception(result.PrintAllErrors(false));
Console.WriteLine("WHO Vita: L/R tabs, D-pad menu focus/hero choice, Enter confirm, pointer fallback; fullscreen row/action removed; "+edits.Count+" input events updated");
