using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using Mono.Cecil;
using Mono.Cecil.Cil;
using static Mono.Cecil.Cil.OpCodes;
using I=Mono.Cecil.Cil.Instruction;

// BepInEx 5 preloader. No reference to the game assembly at compile time.
public static class Bokmaal {
    public static IEnumerable<string> TargetDLLs { get { yield return "Assembly-CSharp.dll"; } }
    const string Flag="mortelil.nb.enabled";
    const string Key="LANGUAGE_MORTELIL_NB";
    static void Before(MethodDefinition m,I target,params I[] code) {
        var il=m.Body.GetILProcessor();
        foreach(var i in code) il.InsertBefore(target,i);
    }
    static void Start(MethodDefinition m,params I[] code) { Before(m,m.Body.Instructions[0],code); }
    static MethodDefinition Find(TypeDefinition t,string name) {
        return t.Methods.Single(x=>x.Name==name);
    }
    static bool Matches(string path,string hash) {
        if(!File.Exists(path))return false;
        using(var h=SHA256.Create())
            return BitConverter.ToString(h.ComputeHash(File.ReadAllBytes(path))).Replace("-","").ToLowerInvariant()==hash;
    }
    public static void Patch(AssemblyDefinition assembly) {
        var root=Path.Combine(BepInEx.Paths.GameRootPath,"Untitled_Data");
        var tables=Path.Combine(root,"StreamingAssets/StringTables");
        if(!Matches(Path.Combine(root,"Managed/Assembly-CSharp.dll"),Hashes.Game)
           || !Matches(Path.Combine(tables,"english.json"),Hashes.English)
           || !Matches(Path.Combine(tables,"norwegian.json"),Hashes.Norwegian)) {
            Console.WriteLine("Bokmål deaktivert: feil versjon eller manglende tabell.");
            return;
        }
        var module=assembly.MainModule;
        var setting=module.GetType("LanguageSetting");
        var manager=module.GetType("LocalizationManager");
        var ctor=Find(setting,".ctor");
        var init=Find(setting,".cctor");
        var labels=ctor.Body.Instructions;
        var order=init.Body.Instructions;
        var size=labels.Single(x=>x.OpCode==Ldc_I4_S && (sbyte)x.Operand==14);
        var options=labels.Single(x=>x.OpCode==Call && ((MethodReference)x.Operand).Name=="set_Options");
        var blob=(FieldDefinition)order.Single(x=>x.OpCode==Ldtoken).Operand;
        if(blob.InitialValue.Length!=56 || (sbyte)order[0].Operand!=14)throw new InvalidDataException();
        // Keep the original fourteen IDs in their original order.
        var values=Enumerable.Range(0,14).Select(i=>BitConverter.ToInt32(blob.InitialValue,i*4)).ToList();
        values.Add(15);
        var store=order.Single(x=>x.OpCode==Stsfld);
        while(order[2]!=store)order.RemoveAt(2);
        order[0].Operand=(sbyte)15;
        for(int i=0;i<values.Count;i++)
            Before(init,store,I.Create(Dup),I.Create(Ldc_I4,i),I.Create(Ldc_I4,values[i]),I.Create(Stelem_I4));
        size.Operand=(sbyte)15;
        Before(ctor,options,I.Create(Dup),I.Create(Ldc_I4,14),I.Create(Ldstr,Key),I.Create(Stelem_Ref));
        var name=Find(manager,"GetNameOfLangugae");
        Start(name,I.Create(Ldarg_1),I.Create(Ldc_I4,15),I.Create(Bne_Un,name.Body.Instructions[0]),
              I.Create(Ldstr,"norwegian"),I.Create(Ret));
        var lookup=manager.Methods.Single(x=>x.Name=="GetLocalizedValue" && x.Parameters.Count==1);
        var eq=module.ImportReference(typeof(string).GetMethod("op_Equality",new[]{typeof(string),typeof(string)}));
        Start(lookup,I.Create(Ldarg_0),I.Create(Ldstr,Key),I.Create(Call,eq),
              I.Create(Brfalse,lookup.Body.Instructions[0]),I.Create(Ldstr,"Norsk bokmål"),I.Create(Ret));

        // Vanilla must never see index 14. Persist zero plus a private flag.
        var prefs=module.GetType("SettingsWardrobe");
        var info=module.GetType("SettingInfo");
        var save=Find(setting,"Save");
        var load=Find(setting,"Load");
        var get=Find(info,"get_Value");
        var put=Find(prefs,"SavePreference");
        Start(save,I.Create(Ldstr,Flag),I.Create(Ldarg_0),I.Create(Callvirt,get),I.Create(Ldc_I4,14),
              I.Create(Ceq),I.Create(Call,put),I.Create(Ldarg_0),I.Create(Callvirt,get),
              I.Create(Ldc_I4,14),I.Create(Bne_Un,save.Body.Instructions[0]),
              I.Create(Ldarg_0),I.Create(Call,Find(info,"get_saveLabel")),I.Create(Ldc_I4_0),I.Create(Call,put),I.Create(Ret));
        var first=load.Body.Instructions[0];
        Start(load,I.Create(Ldstr,Flag),I.Create(Ldc_I4_0),I.Create(Call,Find(prefs,"LoadPreference")),
              I.Create(Brfalse,first),I.Create(Ldarg_0),I.Create(Call,Find(info,"get_saveLabel")),
              I.Create(Ldc_I4_M1),I.Create(Call,Find(prefs,"LoadPreference")),I.Create(Brtrue,first),
              I.Create(Ldarg_0),I.Create(Ldc_I4,14),I.Create(Callvirt,Find(info,"set_Value")),I.Create(Ret));
    }
}
