// Applies patch/ to the loaded vanilla data file.
//   env UT_MANIFEST  patch/manifest.json
//   env UT_CODE      folder of complete .gml files to compile (new entries and
//                    changed vanilla entries, made by tools/build_patch.py)
//   env UT_ASSETS    patch/assets: sprite frames, masks, backgrounds, sounds
// Assets are appended in manifest order, which is the order of upstream's
// game, so asset indices compiled into code stay the same.
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Text.Json.Nodes;
using ImageMagick;
using UndertaleModLib.Util;

EnsureDataLoaded();

var M = JsonNode.Parse(File.ReadAllText(Environment.GetEnvironmentVariable("UT_MANIFEST"))).AsObject();
string codeDir = Environment.GetEnvironmentVariable("UT_CODE");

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

// Pixel and audio assets from patch/assets. Every frame and background image
// is packed whole onto new texture pages.
string assets = Environment.GetEnvironmentVariable("UT_ASSETS");
const int PageSize = 1024, Gap = 2;
var pending = new List<(MagickImage img, UndertaleTexturePageItem tpi)>();
UndertaleTexturePageItem Load(string rel)
{
    var img = new MagickImage(Path.Combine(assets, rel));
    var t = new UndertaleTexturePageItem
    {
        SourceWidth = (ushort)img.Width, SourceHeight = (ushort)img.Height, TargetX = 0, TargetY = 0,
        TargetWidth = (ushort)img.Width, TargetHeight = (ushort)img.Height,
        BoundingWidth = (ushort)img.Width, BoundingHeight = (ushort)img.Height,
    };
    pending.Add((img, t));
    return t;
}

foreach (var (name, j) in M["sprites"].AsObject())
{
    var s = new UndertaleSprite
    {
        Name = Str(name), Width = j["width"].GetValue<uint>(), Height = j["height"].GetValue<uint>(),
        OriginX = j["origin"][0].GetValue<int>(), OriginY = j["origin"][1].GetValue<int>(),
        MarginLeft = j["margins"][0].GetValue<int>(), MarginRight = j["margins"][1].GetValue<int>(),
        MarginBottom = j["margins"][2].GetValue<int>(), MarginTop = j["margins"][3].GetValue<int>(),
        BBoxMode = j["bbox_mode"].GetValue<uint>(), SepMasks = Enum.Parse<UndertaleSprite.SepMaskType>(Get(j, "sep_masks")),
        Transparent = j["transparent"].GetValue<bool>(), Smooth = j["smooth"].GetValue<bool>(), Preload = j["preload"].GetValue<bool>(),
    };
    for (int i = 0; i < j["frames"].GetValue<int>(); i++)
        s.Textures.Add(new UndertaleSprite.TextureEntry { Texture = Load($"sprites/{name}_{i}.png") });
    for (int i = 0; i < j["masks"].GetValue<int>(); i++)
    {
        var mask = s.NewMaskEntry(Data);
        mask.Data = TextureWorker.ReadMaskData(Path.Combine(assets, $"masks/{name}_{i}.png"), (int)s.Width, (int)s.Height);
        s.CollisionMasks.Add(mask);
    }
    Data.Sprites.Add(s);
}
foreach (var (name, j) in M["backgrounds"].AsObject())
{
    var b = j["replaces_vanilla"].GetValue<bool>() ? Need(Data.Backgrounds, name, "background") : new UndertaleBackground { Name = Str(name) };
    b.Texture = Load($"backgrounds/{name}.png");
    b.Transparent = j["transparent"].GetValue<bool>(); b.Smooth = j["smooth"].GetValue<bool>(); b.Preload = j["preload"].GetValue<bool>();
    if (!Data.Backgrounds.Contains(b)) Data.Backgrounds.Add(b);
}
foreach (var (name, j) in M["sounds"].AsObject())
{
    var s = new UndertaleSound
    {
        Name = Str(name), File = Str(Get(j, "file")), Type = Str(Get(j, "type")), Flags = (UndertaleSound.AudioEntryFlags)j["flags"].GetValue<uint>(),
        Effects = j["effects"].GetValue<uint>(), Volume = j["volume"].GetValue<float>(), Pitch = j["pitch"].GetValue<float>(),
        Preload = j["preload"].GetValue<bool>(), GroupID = j["group_id"].GetValue<int>(), AudioID = -1,
    };
    if (j["embedded"].GetValue<bool>())
    {
        var audio = new UndertaleEmbeddedAudio { Name = Str($"EmbeddedSound {Data.EmbeddedAudio.Count}"), Data = File.ReadAllBytes(Path.Combine(assets, "sounds", Get(j, "file"))) };
        Data.EmbeddedAudio.Add(audio);
        s.AudioFile = audio; s.AudioID = Data.EmbeddedAudio.Count - 1;
    }
    if (Data.AudioGroups.Count > s.GroupID) s.AudioGroup = Data.AudioGroups[s.GroupID];
    Data.Sounds.Add(s);
}

// Shelf-pack the images, tallest first, onto as many pages as needed.
var order = pending.OrderByDescending(p => p.img.Height).ThenByDescending(p => p.img.Width).ToList();
while (order.Count > 0)
{
    var page = new MagickImage(MagickColors.Transparent, PageSize, PageSize);
    var tex = new UndertaleEmbeddedTexture { Name = Str($"Texture {Data.EmbeddedTextures.Count}") };
    int x = 0, y = 0, shelf = 0;
    var placed = new List<(MagickImage img, UndertaleTexturePageItem tpi)>();
    foreach (var p in order)
    {
        if (p.img.Width > PageSize || p.img.Height > PageSize) throw new Exception("image larger than a texture page");
        if (x + p.img.Width > PageSize) { x = 0; y += shelf + Gap; shelf = 0; }
        if (y + p.img.Height > PageSize) break;
        page.Composite(p.img, x, y, CompositeOperator.Copy);
        p.tpi.SourceX = (ushort)x; p.tpi.SourceY = (ushort)y; p.tpi.TexturePage = tex;
        p.tpi.Name = Str($"PageItem {Data.TexturePageItems.Count}");
        Data.TexturePageItems.Add(p.tpi);
        placed.Add(p);
        x += (int)p.img.Width + Gap; shelf = Math.Max(shelf, (int)p.img.Height);
    }
    if (placed.Count == 0) throw new Exception("could not place an image");
    // Dates in the PNG would make every build differ.
    page.Settings.SetDefine(MagickFormat.Png, "exclude-chunks", "date,tIME,tEXt,zTXt,iTXt");
    tex.TextureData.Image = GMImage.FromPng(page.ToByteArray(MagickFormat.Png32));
    Data.EmbeddedTextures.Add(tex);
    foreach (var p in placed) { order.Remove(p); p.img.Dispose(); }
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
