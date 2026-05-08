import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  sources: defineTable({
    filename: v.string(),
    file_path: v.string(),
    source_type: v.string(),
    raw_content: v.string(),
    ingested_at: v.string(),
  }),
  insights: defineTable({
    source_id: v.id("sources"),
    content: v.string(),
    density_score: v.number(),
    embedding: v.array(v.float64()),
    topic_tags: v.array(v.string()),
  }).vectorIndex("by_embedding", {
    vectorField: "embedding",
    dimensions: 384,
  }),
});
