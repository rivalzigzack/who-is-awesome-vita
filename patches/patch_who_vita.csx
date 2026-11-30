using System;
using UndertaleModLib;
using UndertaleModLib.Compiler;
using UndertaleModLib.Decompiler;
using Underanalyzer.Decompiler;
EnsureDataLoaded();
var context=new GlobalDecompileContext(Data);
string Read(string n)=>new DecompileContext(context,Data.Code.ByName(n),new DecompileSettings{UseSemicolon=true}).DecompileToString();
var imports=new CodeImportGroup(Data){AutoCreateAssets=false};
string config=Read("gml_GlobalScript_scrScreenConfig");
if(!config.Contains("global.screen_config_width") || !config.Contains("camera_set_view_size(view_camera[3]"))throw new Exception("Unexpected display setup");
imports.QueueReplace("gml_GlobalScript_scrScreenConfig",@"
function scrScreenConfig()
{
    window_set_size(960, 544);
    global.screen_config_width = 960;
    global.screen_config_height = 540;
    view_visible[0] = false;
    camera_set_view_pos(view_camera[3], 0, 0);
    camera_set_view_size(view_camera[3], 384, 216);
    view_xport[3] = 0;
    view_yport[3] = 2;
    view_wport[3] = 960;
    view_hport[3] = 540;
    view_visible[3] = true;
    view_enabled = true;
}
");
string init=Read("gml_Object_init_Create_0");
if(!init.Contains("global.screen_config_width = 1280;") || !init.Contains("global.screen_config_height = 720;"))throw new Exception("Unexpected default size");
init=init.Replace("global.screen_config_width = 1280;","global.screen_config_width = 960;").Replace("global.screen_config_height = 720;","global.screen_config_height = 540;");
imports.QueueReplace("gml_Object_init_Create_0",init);
string csv=Read("gml_GlobalScript_csv_load");
var lines=csv.Split('\n');int removed=0;
for(int i=0;i<lines.Length;i++)if(lines[i].TrimStart().StartsWith("csv_trace(")){lines[i]="";removed++;}
if(removed!=2)throw new Exception("Unexpected CSV trace implementation");
imports.QueueReplace("gml_GlobalScript_csv_load",string.Join("\n",lines));
var result=imports.Import();if(!result.Successful)throw new Exception(result.PrintAllErrors(false));
Console.WriteLine("Who Is Awesome: Vita viewport 960x540; original game camera 384x216; CSV debug IO removed");
