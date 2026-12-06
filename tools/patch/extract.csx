// Writes patch/manifest.json: every non-code difference between the loaded
// vanilla data file and a patched one (env UT_PATCHED), as data we own.
// Pixel and audio assets are written to patch/assets (env UT_ASSETS). Used once
// to import upstream's patch, and again to check that a rebuilt data file has
// no drift (UT_ASSETS_CHECK=1).
// Usage: UndertaleModCli load <vanilla data.win> -s extract.csx
//        env UT_PATCHED = patched data.win, UT_MANIFEST_OUT = output json
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Text.Json;
using System.Text.Json.Nodes;
using ImageMagick;

EnsureDataLoaded();

UndertaleData P;
using (var fs = File.OpenRead(Environment.GetEnvironmentVariable("UT_PATCHED")))
    P = UndertaleIO.Read(fs);
var V = Data;

string N(UndertaleNamedResource r) => r?.Name?.Content;
JsonArray Names<T>(IEnumerable<T> items) where T : UndertaleNamedResource => new JsonArray(items.Select(i => (JsonNode)N(i)).ToArray());
HashSet<string> VNames<T>(IList<T> list) where T : UndertaleNamedResource => list.Select(x => N(x)).ToHashSet();

JsonObject Obj(UndertaleGameObject o)
{
    var events = new JsonArray();
    for (int t = 0; t < o.Events.Count; t++)
        foreach (var e in o.Events[t])
            events.Add(new JsonObject { ["type"] = t, ["subtype"] = e.EventSubtype, ["code"] = new JsonArray(e.Actions.Select(a => (JsonNode)N(a.CodeId)).ToArray()) });
    return new JsonObject
    {
        ["sprite"] = N(o.Sprite), ["mask"] = N(o.TextureMaskId), ["parent"] = N(o.ParentId),
        ["visible"] = o.Visible, ["solid"] = o.Solid, ["persistent"] = o.Persistent, ["depth"] = o.Depth,
        ["events"] = events,
    };
}

JsonObject Inst(UndertaleRoom.GameObject i) => new JsonObject
{
    ["id"] = i.InstanceID, ["object"] = N(i.ObjectDefinition), ["x"] = i.X, ["y"] = i.Y,
    ["scale_x"] = i.ScaleX, ["scale_y"] = i.ScaleY, ["rotation"] = i.Rotation, ["color"] = i.Color,
    ["creation_code"] = N(i.CreationCode), ["pre_create_code"] = N(i.PreCreateCode),
};

JsonObject Tile(UndertaleRoom.Tile t) => new JsonObject
{
    ["id"] = t.InstanceID, ["background"] = N(t.BackgroundDefinition), ["x"] = t.X, ["y"] = t.Y,
    ["source_x"] = t.SourceX, ["source_y"] = t.SourceY, ["width"] = t.Width, ["height"] = t.Height,
    ["depth"] = t.TileDepth, ["scale_x"] = t.ScaleX, ["scale_y"] = t.ScaleY, ["color"] = t.Color,
};

// Instance and tile changes keyed by id: removed ids, then added or replaced entries.
void ListDiff<T>(JsonObject into, string key, IList<T> v, IList<T> p, Func<T, uint> id, Func<T, JsonObject> json)
{
    var vm = v.ToDictionary(id, json);
    var pm = p.ToDictionary(id, json);
    var remove = vm.Keys.Where(k => !pm.ContainsKey(k) || !JsonNode.DeepEquals(vm[k], pm[k])).Select(k => (JsonNode)k).ToArray();
    var add = p.Where(x => !vm.ContainsKey(id(x)) || !JsonNode.DeepEquals(vm[id(x)], pm[id(x)])).Select(x => (JsonNode)json(x)).ToArray();
    if (remove.Length > 0) into[key + "_remove"] = new JsonArray(remove);
    if (add.Length > 0) into[key + "_add"] = new JsonArray(add);
}

JsonObject Room(UndertaleRoom r)
{
    var bgs = new JsonArray();
    for (int i = 0; i < r.Backgrounds.Count; i++)
    {
        var b = r.Backgrounds[i];
        if (!b.Enabled && b.BackgroundDefinition is null) continue;
        bgs.Add(new JsonObject { ["index"] = i, ["background"] = N(b.BackgroundDefinition), ["enabled"] = b.Enabled, ["foreground"] = b.Foreground,
            ["x"] = b.X, ["y"] = b.Y, ["tile_x"] = b.TiledHorizontally, ["tile_y"] = b.TiledVertically, ["speed_x"] = b.SpeedX, ["speed_y"] = b.SpeedY, ["stretch"] = b.Stretch });
    }
    var views = new JsonArray();
    for (int i = 0; i < r.Views.Count; i++)
    {
        var v = r.Views[i];
        if (!v.Enabled) continue;
        views.Add(new JsonObject { ["index"] = i, ["view"] = new JsonArray(v.ViewX, v.ViewY, v.ViewWidth, v.ViewHeight),
            ["port"] = new JsonArray(v.PortX, v.PortY, v.PortWidth, v.PortHeight), ["border"] = new JsonArray(v.BorderX, v.BorderY),
            ["speed"] = new JsonArray(v.SpeedX, v.SpeedY), ["follow"] = N(v.ObjectId) });
    }
    return new JsonObject
    {
        ["caption"] = r.Caption?.Content ?? "", ["width"] = r.Width, ["height"] = r.Height, ["speed"] = r.Speed,
        ["persistent"] = r.Persistent, ["color"] = r.BackgroundColor, ["draw_color"] = r.DrawBackgroundColor,
        ["flags"] = (uint)r.Flags, ["creation_code"] = N(r.CreationCodeId),
        ["backgrounds"] = bgs, ["views"] = views,
        ["instances"] = new JsonArray(r.GameObjects.Select(i => (JsonNode)Inst(i)).ToArray()),
        ["tiles"] = new JsonArray(r.Tiles.Select(t => (JsonNode)Tile(t)).ToArray()),
    };
}

var m = new JsonObject();
m["game_name"] = P.GeneralInfo.Name.Content;
m["display_name"] = P.GeneralInfo.DisplayName.Content;
m["file_name"] = P.GeneralInfo.FileName.Content;

// Pixel and audio assets. Files go to UT_ASSETS (patch/assets). With
// UT_ASSETS_CHECK=1 nothing is written: the pixels and audio are compared with
// the files there instead, and any difference fails the script.
string assets = Environment.GetEnvironmentVariable("UT_ASSETS");
bool check = Environment.GetEnvironmentVariable("UT_ASSETS_CHECK") == "1";
var mismatches = new List<string>();
var worker = new UndertaleModLib.Util.TextureWorker();
byte[] Pixels(IMagickImage<byte> img) => img.GetPixels().ToByteArray(PixelMapping.RGBA);
void Image(IMagickImage<byte> img, string rel)
{
    string path = Path.Combine(assets, rel);
    if (check)
    {
        if (!File.Exists(path)) { mismatches.Add(rel + " missing"); return; }
        using var disk = new MagickImage(path);
        if (disk.Width != img.Width || disk.Height != img.Height || !Pixels(disk).SequenceEqual(Pixels(img))) mismatches.Add(rel);
        return;
    }
    Directory.CreateDirectory(Path.GetDirectoryName(path));
    img.Strip();
    img.Write(path, MagickFormat.Png32);
}
void Bytes(byte[] data, string rel)
{
    string path = Path.Combine(assets, rel);
    if (check) { if (!File.Exists(path) || !File.ReadAllBytes(path).SequenceEqual(data)) mismatches.Add(rel); return; }
    Directory.CreateDirectory(Path.GetDirectoryName(path));
    File.WriteAllBytes(path, data);
}
string TexHash(UndertaleTexturePageItem t)
{
    if (t is null) return "-";
    using var img = worker.GetTextureFor(t, "x", true);
    return Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(Pixels(img)));
}

var vs = VNames(V.Sprites); var vb = VNames(V.Backgrounds); var vsnd = VNames(V.Sounds);
var sprites = new JsonObject();
foreach (var s in P.Sprites.Where(s => !vs.Contains(N(s))))
{
    for (int i = 0; i < s.Textures.Count; i++)
    {
        using var img = worker.GetTextureFor(s.Textures[i].Texture, N(s), true);
        Image(img, $"sprites/{N(s)}_{i}.png");
    }
    for (int i = 0; i < s.CollisionMasks.Count; i++)
    {
        using var img = UndertaleModLib.Util.TextureWorker.GetCollisionMaskImage(s.CollisionMasks[i], (int)s.Width, (int)s.Height);
        Image(img, $"masks/{N(s)}_{i}.png");
    }
    sprites[N(s)] = new JsonObject
    {
        ["width"] = s.Width, ["height"] = s.Height, ["origin"] = new JsonArray(s.OriginX, s.OriginY),
        ["margins"] = new JsonArray(s.MarginLeft, s.MarginRight, s.MarginBottom, s.MarginTop),
        ["bbox_mode"] = s.BBoxMode, ["sep_masks"] = s.SepMasks.ToString(),
        ["transparent"] = s.Transparent, ["smooth"] = s.Smooth, ["preload"] = s.Preload,
        ["frames"] = s.Textures.Count, ["masks"] = s.CollisionMasks.Count,
    };
}
m["sprites"] = sprites;

var backgrounds = new JsonObject();
foreach (var b in P.Backgrounds)
{
    var vbg = V.Backgrounds.ByName(N(b));
    if (vbg is not null && TexHash(vbg.Texture) == TexHash(b.Texture)) continue;
    using (var img = worker.GetTextureFor(b.Texture, N(b), true)) Image(img, $"backgrounds/{N(b)}.png");
    backgrounds[N(b)] = new JsonObject { ["transparent"] = b.Transparent, ["smooth"] = b.Smooth, ["preload"] = b.Preload, ["replaces_vanilla"] = vbg is not null };
}
m["backgrounds"] = backgrounds;

var sounds = new JsonObject();
foreach (var s in P.Sounds.Where(s => !vsnd.Contains(N(s))))
{
    if (s.AudioFile is not null) Bytes(s.AudioFile.Data, $"sounds/{s.File.Content}");
    sounds[N(s)] = new JsonObject
    {
        ["file"] = s.File?.Content, ["type"] = s.Type?.Content, ["flags"] = (uint)s.Flags, ["effects"] = s.Effects,
        ["volume"] = s.Volume, ["pitch"] = s.Pitch, ["preload"] = s.Preload, ["group_id"] = s.GroupID,
        ["embedded"] = s.AudioFile is not null,
    };
}
m["sounds"] = sounds;
if (mismatches.Count > 0) throw new Exception("assets differ from patch/assets: " + string.Join(", ", mismatches));

var vsc = VNames(V.Scripts);
var scripts = new JsonObject();
foreach (var s in P.Scripts.Where(s => !vsc.Contains(N(s)))) scripts[N(s)] = N(s.Code);
m["scripts"] = scripts;

var objects = new JsonObject();
foreach (var o in P.GameObjects)
{
    var vo = V.GameObjects.ByName(N(o));
    var j = Obj(o);
    if (vo is null || !JsonNode.DeepEquals(Obj(vo), j)) { j["new"] = vo is null; objects[N(o)] = j; }
}
m["objects"] = objects;

var rooms = new JsonObject();
foreach (var r in P.Rooms)
{
    var vr = V.Rooms.ByName(N(r));
    if (vr is null) { var j = Room(r); j["new"] = true; rooms[N(r)] = j; continue; }
    var d = new JsonObject();
    var a = Room(vr); var b = Room(r);
    foreach (var k in new[] { "caption", "width", "height", "speed", "persistent", "color", "draw_color", "flags", "creation_code", "backgrounds", "views" })
        if (!JsonNode.DeepEquals(a[k], b[k])) d[k] = b[k].DeepClone();
    ListDiff(d, "instances", vr.GameObjects, r.GameObjects, i => i.InstanceID, Inst);
    ListDiff(d, "tiles", vr.Tiles, r.Tiles, t => t.InstanceID, Tile);
    if (d.Count > 0) rooms[N(r)] = d;
}
m["rooms"] = rooms;

File.WriteAllText(Environment.GetEnvironmentVariable("UT_MANIFEST_OUT"),
    m.ToJsonString(new JsonSerializerOptions { WriteIndented = true }).Replace("\r\n", "\n") + "\n");
