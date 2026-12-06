// Applies patch/ to the loaded vanilla data file.
//   env UT_MANIFEST  patch/manifest.json
//   env UT_CODE      folder of complete .gml files to compile (new entries and
//                    changed vanilla entries, made by tools/build_patch.py)
//   env UT_DONOR     data file the pixel and audio assets listed in the manifest
//                    are copied from (upstream's patched game)
// Assets are appended in manifest order, which is the order of upstream's
// game, so asset indices compiled into code stay the same.
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Text.Json.Nodes;
using System.Security.Cryptography;
using ImageMagick;
using UndertaleModLib.Util;

EnsureDataLoaded();

var M = JsonNode.Parse(File.ReadAllText(Environment.GetEnvironmentVariable("UT_MANIFEST"))).AsObject();
string codeDir = Environment.GetEnvironmentVariable("UT_CODE");
UndertaleData D;
using (var fs = File.OpenRead(Environment.GetEnvironmentVariable("UT_DONOR")))
    D = UndertaleIO.Read(fs);

UndertaleString Str(string s) => s is null ? null : Data.Strings.MakeString(s);
string Get(JsonNode n, string k) => n[k]?.GetValue<string>();
T Need<T>(IList<T> list, string name, string kind) where T : UndertaleNamedResource
{
    if (name is null) return default;
    var r = list.FirstOrDefault(x => x.Name?.Content == name);
    if (r is null) throw new Exception($"{kind} '{name}' not found");
    return r;
}
UndertaleCode Code(string name) => name is null ? null : Need(Data.Code, name, "code entry");

// General info.
Data.GeneralInfo.Name = Str(Get(M, "game_name"));
Data.GeneralInfo.DisplayName = Str(Get(M, "display_name"));
Data.GeneralInfo.FileName = Str(Get(M, "file_name"));

// Donor texture pages: reuse a vanilla page with the same pixels, else copy it.
var worker = new TextureWorker();
string PageHash(UndertaleEmbeddedTexture t)
{
    using var img = worker.GetEmbeddedTexture(t);
    return Convert.ToHexString(SHA256.HashData(img.GetPixels().ToByteArray(PixelMapping.RGBA)));
}
var vanillaPages = new Dictionary<string, UndertaleEmbeddedTexture>();
foreach (var t in Data.EmbeddedTextures) vanillaPages.TryAdd(PageHash(t), t);
var pageMap = new Dictionary<UndertaleEmbeddedTexture, UndertaleEmbeddedTexture>();
UndertaleEmbeddedTexture Page(UndertaleEmbeddedTexture d)
{
    if (pageMap.TryGetValue(d, out var have)) return have;
    if (!vanillaPages.TryGetValue(PageHash(d), out var page))
    {
        page = d;
        page.Name = Str($"Texture {Data.EmbeddedTextures.Count}");
        Data.EmbeddedTextures.Add(page);
    }
    return pageMap[d] = page;
}
UndertaleTexturePageItem Tpi(UndertaleTexturePageItem t)
{
    if (t is null || Data.TexturePageItems.Contains(t)) return t;
    t.TexturePage = Page(t.TexturePage);
    t.Name = Str($"PageItem {Data.TexturePageItems.Count}");
    Data.TexturePageItems.Add(t);
    return t;
}

foreach (var n in M["donor_sprites"].AsArray())
{
    var s = Need(D.Sprites, n.GetValue<string>(), "donor sprite");
    s.Name = Str(s.Name.Content);
    foreach (var f in s.Textures) f.Texture = Tpi(f.Texture);
    Data.Sprites.Add(s);
}
foreach (var n in M["donor_backgrounds"].AsArray())
{
    var b = Need(D.Backgrounds, n.GetValue<string>(), "donor background");
    var tex = Tpi(b.Texture);
    var mine = Data.Backgrounds.ByName(b.Name.Content);
    if (mine is not null) { mine.Texture = tex; continue; }
    b.Name = Str(b.Name.Content);
    b.Texture = tex;
    Data.Backgrounds.Add(b);
}
foreach (var n in M["donor_sounds"].AsArray())
{
    var s = Need(D.Sounds, n.GetValue<string>(), "donor sound");
    s.Name = Str(s.Name.Content); s.Type = Str(s.Type?.Content); s.File = Str(s.File?.Content);
    if (s.AudioFile is not null) { Data.EmbeddedAudio.Add(s.AudioFile); s.AudioFile.Name = Str($"EmbeddedSound {Data.EmbeddedAudio.Count - 1}"); s.AudioID = Data.EmbeddedAudio.Count - 1; }
    if (s.AudioGroup is not null) s.AudioGroup = Data.AudioGroups[D.AudioGroups.IndexOf(s.AudioGroup)];
    Data.Sounds.Add(s);
}

// Objects: create new ones first so parents and room instances resolve.
var objects = M["objects"].AsObject();
foreach (var (name, o) in objects)
    if (o["new"].GetValue<bool>())
        Data.GameObjects.Add(new UndertaleGameObject { Name = Str(name) });
foreach (var (name, o) in objects)
{
    var g = Need(Data.GameObjects, name, "object");
    g.Sprite = Data.Sprites.ByName(Get(o, "sprite") ?? "\0");
    g.TextureMaskId = Data.Sprites.ByName(Get(o, "mask") ?? "\0");
    g.ParentId = Data.GameObjects.ByName(Get(o, "parent") ?? "\0");
    g.Visible = o["visible"].GetValue<bool>(); g.Solid = o["solid"].GetValue<bool>();
    g.Persistent = o["persistent"].GetValue<bool>(); g.Depth = o["depth"].GetValue<int>();
}

// Scripts and new code entries, named so the compiler can resolve calls.
foreach (var (name, code) in M["scripts"].AsObject())
{
    var c = Data.Code.ByName(code.GetValue<string>()) ?? UndertaleCode.CreateEmptyEntry(Data, code.GetValue<string>());
    Data.Scripts.Add(new UndertaleScript { Name = Str(name), Code = c });
}

// Rooms. Instances and tiles first, code links after compiling.
var codeLinks = new List<Action>();
UndertaleRoom.GameObject Inst(UndertaleRoom room, JsonNode i)
{
    var g = new UndertaleRoom.GameObject
    {
        InstanceID = i["id"].GetValue<uint>(), ObjectDefinition = Need(Data.GameObjects, Get(i, "object"), "object"),
        X = i["x"].GetValue<int>(), Y = i["y"].GetValue<int>(), ScaleX = i["scale_x"].GetValue<float>(), ScaleY = i["scale_y"].GetValue<float>(),
        Rotation = i["rotation"].GetValue<float>(), Color = i["color"].GetValue<uint>(),
    };
    string cc = Get(i, "creation_code"), pc = Get(i, "pre_create_code");
    codeLinks.Add(() => { g.CreationCode = Code(cc); g.PreCreateCode = Code(pc); });
    return g;
}
UndertaleRoom.Tile Tile(JsonNode t) => new UndertaleRoom.Tile
{
    InstanceID = t["id"].GetValue<uint>(), BackgroundDefinition = Need(Data.Backgrounds, Get(t, "background"), "background"),
    X = t["x"].GetValue<int>(), Y = t["y"].GetValue<int>(), SourceX = t["source_x"].GetValue<int>(), SourceY = t["source_y"].GetValue<int>(),
    Width = t["width"].GetValue<uint>(), Height = t["height"].GetValue<uint>(), TileDepth = t["depth"].GetValue<int>(),
    ScaleX = t["scale_x"].GetValue<float>(), ScaleY = t["scale_y"].GetValue<float>(), Color = t["color"].GetValue<uint>(),
};
void RoomProps(UndertaleRoom r, JsonNode j)
{
    if (j["caption"] is not null) r.Caption = Str(Get(j, "caption"));
    if (j["width"] is not null) r.Width = j["width"].GetValue<uint>();
    if (j["height"] is not null) r.Height = j["height"].GetValue<uint>();
    if (j["speed"] is not null) r.Speed = j["speed"].GetValue<uint>();
    if (j["persistent"] is not null) r.Persistent = j["persistent"].GetValue<bool>();
    if (j["color"] is not null) r.BackgroundColor = j["color"].GetValue<uint>();
    if (j["draw_color"] is not null) r.DrawBackgroundColor = j["draw_color"].GetValue<bool>();
    if (j["flags"] is not null) r.Flags = (UndertaleRoom.RoomEntryFlags)j["flags"].GetValue<uint>();
    if (j.AsObject().ContainsKey("creation_code")) { string cc = Get(j, "creation_code"); codeLinks.Add(() => r.CreationCodeId = Code(cc)); }
    if (j["backgrounds"] is JsonArray bgs)
        foreach (var b in bgs)
        {
            var rb = r.Backgrounds[b["index"].GetValue<int>()];
            rb.BackgroundDefinition = Data.Backgrounds.ByName(Get(b, "background") ?? "\0");
            rb.Enabled = b["enabled"].GetValue<bool>(); rb.Foreground = b["foreground"].GetValue<bool>();
            rb.X = b["x"].GetValue<int>(); rb.Y = b["y"].GetValue<int>();
            rb.TiledHorizontally = b["tile_x"].GetValue<bool>(); rb.TiledVertically = b["tile_y"].GetValue<bool>();
            rb.SpeedX = b["speed_x"].GetValue<int>(); rb.SpeedY = b["speed_y"].GetValue<int>(); rb.Stretch = b["stretch"].GetValue<bool>();
        }
    if (j["views"] is JsonArray views)
        foreach (var v in views)
        {
            var rv = r.Views[v["index"].GetValue<int>()];
            rv.Enabled = true;
            var a = v["view"].AsArray(); rv.ViewX = a[0].GetValue<int>(); rv.ViewY = a[1].GetValue<int>(); rv.ViewWidth = a[2].GetValue<int>(); rv.ViewHeight = a[3].GetValue<int>();
            a = v["port"].AsArray(); rv.PortX = a[0].GetValue<int>(); rv.PortY = a[1].GetValue<int>(); rv.PortWidth = a[2].GetValue<int>(); rv.PortHeight = a[3].GetValue<int>();
            a = v["border"].AsArray(); rv.BorderX = a[0].GetValue<uint>(); rv.BorderY = a[1].GetValue<uint>();
            a = v["speed"].AsArray(); rv.SpeedX = a[0].GetValue<int>(); rv.SpeedY = a[1].GetValue<int>();
            rv.ObjectId = Data.GameObjects.ByName(Get(v, "follow") ?? "\0");
        }
}
foreach (var (name, j) in M["rooms"].AsObject())
{
    UndertaleRoom r;
    if (j["new"]?.GetValue<bool>() == true)
    {
        r = new UndertaleRoom { Name = Str(name) };
        Data.Rooms.Add(r);
        RoomProps(r, j);
        foreach (var i in j["instances"].AsArray()) r.GameObjects.Add(Inst(r, i));
        foreach (var t in j["tiles"].AsArray()) r.Tiles.Add(Tile(t));
        continue;
    }
    r = Need(Data.Rooms, name, "room");
    RoomProps(r, j);
    // Removed and replaced entries go; replacements take the removed slot so the order is kept.
    void Edit<T>(IList<T> list, Func<T, uint> id, string key, Func<JsonNode, T> make)
    {
        var remove = (j[key + "_remove"]?.AsArray() ?? new JsonArray()).Select(x => x.GetValue<uint>()).ToHashSet();
        var add = (j[key + "_add"]?.AsArray() ?? new JsonArray()).ToList();
        for (int k = 0; k < list.Count; k++)
        {
            if (!remove.Contains(id(list[k]))) continue;
            var rep = add.FirstOrDefault(a => a["id"].GetValue<uint>() == id(list[k]));
            if (rep is null) { list.RemoveAt(k); k--; }
            else { list[k] = make(rep); add.Remove(rep); }
        }
        foreach (var a in add) list.Add(make(a));
    }
    Edit(r.GameObjects, x => x.InstanceID, "instances", i => Inst(r, i));
    Edit(r.Tiles, x => x.InstanceID, "tiles", Tile);
}
Data.GeneralInfo.LastObj = Math.Max(Data.GeneralInfo.LastObj, Data.Rooms.SelectMany(r => r.GameObjects).Max(i => i.InstanceID) + 1);
Data.GeneralInfo.LastTile = Math.Max(Data.GeneralInfo.LastTile, Data.Rooms.SelectMany(r => r.Tiles).Max(t => t.InstanceID) + 1);

// Code: compile every file in UT_CODE. Object events are set from the manifest afterwards.
var import = new UndertaleModLib.Compiler.CodeImportGroup(Data) { AutoCreateAssets = false };
foreach (var f in Directory.GetFiles(codeDir, "*.gml").OrderBy(f => f, StringComparer.Ordinal))
    import.QueueReplace(Path.GetFileNameWithoutExtension(f), File.ReadAllText(f));
import.Import();

foreach (var (name, o) in objects)
{
    var g = Need(Data.GameObjects, name, "object");
    foreach (var list in g.Events) list.Clear();
    foreach (var e in o["events"].AsArray())
    {
        var ev = new UndertaleGameObject.Event { EventSubtype = e["subtype"].GetValue<uint>() };
        foreach (var c in e["code"].AsArray())
            ev.Actions.Add(new UndertaleGameObject.EventAction { CodeId = Code(c.GetValue<string>()) });
        g.Events[e["type"].GetValue<int>()].Add(ev);
    }
}
foreach (var link in codeLinks) link();
