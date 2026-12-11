// Data contract for characters (cast.json). Shared by the browser engine and the Node validator.
import { z } from "zod";

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, "expected a #rrggbb colour");
export const HAIR_STYLES = ["sidePart", "bob", "long", "ponytail", "tufts", "bun", "curly", "spikyTop", "bald", "beanie", "rainHat", "messy", "softLong", "pigtails", "quiff", "swept", "short"] as const;

const torso = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("plain"), color: hex }).strict(),
  z.object({ kind: z.literal("varsity"), color: hex, strip: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("stripes"), color: hex, color2: hex, bands: z.number().int().min(2).max(12).optional() }).strict(),
  z.object({ kind: z.literal("plaid"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("coat"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("batik"), color: hex, color2: hex, color3: hex.optional() }).strict(),   // collared batik shirt
  z.object({ kind: z.literal("floral"), color: hex, color2: hex, color3: hex.optional() }).strict(),  // small flower print
  z.object({ kind: z.literal("hoodie"), color: hex, color2: hex.optional() }).strict(),              // hood, drawstrings, pocket
  z.object({ kind: z.literal("track"), color: hex, color2: hex, trim: hex.optional() }).strict(),    // zip track jacket: color2 side stripes and collar
  z.object({ kind: z.literal("jacket"), color: hex, color2: hex, trim: hex.optional() }).strict(),   // open jacket with lapels over a color2 shirt
  z.object({ kind: z.literal("vest"), color: hex, color2: hex, trim: hex.optional() }).strict(),     // color shirt under a color2 utility vest with pouches
  z.object({ kind: z.literal("suit"), color: hex, color2: hex, trim: hex.optional() }).strict(),     // space / flight suit: panels, color2 stripes, chest unit
  z.object({ kind: z.literal("robe"), color: hex, color2: hex, trim: hex }).strict(),                // long open robe: color2 inner, trim edging
  z.object({ kind: z.literal("apron"), color: hex, color2: hex, trim: hex.optional() }).strict(),    // color shirt, color2 apron with pocket
  z.object({ kind: z.literal("camo"), color: hex, color2: hex, color3: hex }).strict(),              // camouflage blotches
  z.object({ kind: z.literal("armor"), color: hex, color2: hex, trim: hex.optional() }).strict(),    // plate armour: color plates, color2 shade, trim emblem
  z.object({ kind: z.literal("overalls"), color: hex, color2: hex, trim: hex.optional() }).strict(), // color shirt, color2 bib and straps
  z.object({ kind: z.literal("sweater"), color: hex, color2: hex, color3: hex.optional() }).strict(),// knit sweater with color2 cross / zigzag bands
  z.object({ kind: z.literal("uniform"), color: hex, color2: hex, trim: hex.optional() }).strict(),  // service shirt: collar, two flap pockets, color2 badge and patch, trim buttons
  z.object({ kind: z.literal("koko"), color: hex, color2: hex }).strict(),                           // collarless shirt with a color2 embroidered placket
  z.object({ kind: z.literal("kebaya"), color: hex, color2: hex, trim: hex.optional() }).strict(),   // blouse with a V front, color2 lace motif, trim brooch
  z.object({ kind: z.literal("hiviz"), color: hex, color2: hex }).strict(),                          // work jacket with color2 reflective bands
]);
const pattern = { stripe: hex.optional(), camo: z.tuple([hex, hex]).optional() };
const v3 = z.tuple([z.number(), z.number(), z.number()]);
/** a rigid GLB accessory (public/models/<model>.glb, made with sculta) fixed to a body part */
const accessory = z.object({
  model: z.string(),
  at: z.enum(["head", "chest", "body", "handL", "handR"]).optional(),   // head: origin at the chin; chest: at the waist; body: at the feet
  pos: v3.optional(), rot: v3.optional(), scale: z.union([z.number(), v3]).optional(),
  tint: z.record(z.string(), hex).optional(),                           // material name -> colour
}).strict();
/** drawn face details that stay on every expression */
const faceLook = z.object({
  eyeColor: hex.optional(), brows: hex.optional(), beard: hex.optional(), mustache: hex.optional(),
  freckles: z.boolean().optional(), lashes: z.boolean().optional(), scar: z.boolean().optional(),
}).strict();

export const characterDef = z.object({
  skin: hex,
  hair: z.object({ style: z.enum(HAIR_STYLES), color: hex }).strict(),
  outfit: z.object({
    torso,
    sleeves: z.object({ color: hex, length: z.number().min(0).max(1).optional(), cuff: hex.optional(), ...pattern }).strict().optional(),
    legs: z.object({ color: hex, length: z.number().min(0).max(1).optional(), shoes: hex.optional(), denim: z.boolean().optional(), cargo: z.boolean().optional(), pads: hex.optional(), plaid: hex.optional(), bands: hex.optional(), ...pattern }).strict(),   // plaid = sarung checks, bands = reflective rings
  }).strict(),
  /** body proportions for creatures: arms / legs = limb length factors, slim = width factor of torso and limbs */
  build: z.object({ arms: z.number().min(0.5).max(3).optional(), legs: z.number().min(0.5).max(3).optional(), slim: z.number().min(0.4).max(1.5).optional() }).strict().optional(),
  /** no drawn face at all: a smooth blank head */
  faceless: z.boolean().optional(),
  face: faceLook.optional(),
  accessories: z.array(accessory).optional(),
}).strict();
export type FaceLook = z.infer<typeof faceLook>;

export const castFile = z.record(z.string().regex(/^[a-z][a-zA-Z0-9_]*$/), characterDef);
export type CharacterDef = z.infer<typeof characterDef>;
export type CastFile = z.infer<typeof castFile>;
