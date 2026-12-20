using System;
using System.IO;
using System.Linq;
using System.Reflection;
using BepInEx;
using UnityEngine;
using TMPro;
[BepInPlugin("local.test.goose","Isolated language test","1.0")]
public class Probe:BaseUnityPlugin {
 const BindingFlags F=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Static|BindingFlags.Instance;
 static void Log(string s){File.AppendAllText("probe.log",s+"\n");}
 static object Call(object o,string name,params object[] args){
 return (o as Type??o.GetType()).GetMethods(F).Single(m=>m.Name==name&&m.GetParameters().Length==args.Length).Invoke(o is Type?null:o,args);}
 static string Text(string k){return (string)Call(typeof(LocalizationManager),"GetLocalizedValue",k);}
 int frame;
 void Update(){
 if(++frame!=100)return;
 try{
 var s=(LanguageSetting)Call(Call(typeof(SettingsWardrobe),"get_Instance"),"get_Language");
 foreach(var font in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
 Log("FONT "+font.name+" "+string.Join("", "æøåÆØÅ".Where(x=>font.HasCharacter(x)).Select(x=>x.ToString()).ToArray()));
 Log("system="+Call(typeof(LocalizationManager),"GetSystemLanguage"));
 Log("count="+s.Options.Length+" initial="+s.Value+" "+Text("TITLE_BEGIN")+" / "+Text("TITLE_OPTIONS"));
 foreach(var a in File.ReadAllText("plan.txt").Trim().Split(new char[]{','})){
 if(a=="")break;
 int i=int.Parse(a);
 s.Value=i;Call(s,"Apply");Call(s,"Save");PlayerPrefs.Save();
 Log(i+" "+Text(s.Options[i])+" "+Text("TITLE_BEGIN")+" / "+Text("TITLE_OPTIONS")+" / "+Text("GOAL_RAKE")+" / "+Text("ACTION_BEND")+" / "+Text("GOAL_SPEEDYGARDENEXTRA"));
 if(i==14){
 Log(Text("GOAL_PRUNE")+" / "+Text("TEACHING_GOALS"));
 var marks=(System.Collections.Generic.List<int>)Call(typeof(GoalChecklist),"AllIndexesOf",Text("GOAL_SPEEDYGARDENEXTRA"),"~~");
 var parent=new GameObject("test");parent.SetActive(false);
 var line=new GameObject("strike");line.transform.SetParent(parent.transform);
 var strike=line.AddComponent<Strikethrough>();
 Call(strike,"Unaward");bool off=!line.activeSelf;
 Call(strike,"Award");Log("marks="+marks.Count+" award="+(off&&line.activeSelf));
 Destroy(parent);
 object style=new StrikethroughStyleMultiLanguage();
 Log("latin="+Call(style,"GetStyleForCurrentLanguage").Equals(Call(style,"GetStyleFor",(LocalizationLanguage)1)));
 }
 Log("UI "+string.Join("|",Resources.FindObjectsOfTypeAll<TMP_Text>().Select(t=>t.text).Where(x=>x=="Begynn"||x=="Begin"||x=="Innstillinger"||x=="Options").ToArray()));
 }
 Log("DONE");
 }catch(Exception e){Log(e.ToString());}
 Application.Quit();
 }
}
