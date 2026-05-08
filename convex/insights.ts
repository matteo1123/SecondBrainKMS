import { action, internalQuery, mutation } from "./_generated/server";
import { v } from "convex/values";
import { internal } from "./_generated/api";

export const ingest = mutation({
  args: {
    source: v.object({
      filename: v.string(),
      file_path: v.string(),
      source_type: v.string(),
      raw_content: v.string(),
      ingested_at: v.string(),
    }),
    insights: v.array(
      v.object({
        content: v.string(),
        density_score: v.number(),
        embedding: v.array(v.float64()),
        topic_tags: v.array(v.string()),
      })
    ),
  },
  handler: async (ctx, args) => {
    // Check if source already exists by filename to avoid duplicates
    const existingSource = await ctx.db
      .query("sources")
      .filter((q) => q.eq(q.field("filename"), args.source.filename))
      .first();

    let sourceId;
    if (existingSource) {
      sourceId = existingSource._id;
    } else {
      sourceId = await ctx.db.insert("sources", args.source);
    }
    
    // Insert all insights
    for (const insight of args.insights) {
      await ctx.db.insert("insights", {
        source_id: sourceId,
        ...insight,
      });
    }
  },
});

export const getInsight = internalQuery({
  args: { id: v.id("insights") },
  handler: async (ctx, args) => {
    return await ctx.db.get(args.id);
  },
});

export const searchInsights = action({
  args: {
    query_embedding: v.array(v.float64()),
    match_count: v.number(),
  },
  handler: async (ctx, args) => {
    const results = await ctx.vectorSearch("insights", "by_embedding", {
      vector: args.query_embedding,
      limit: args.match_count,
    });
    
    const insights = await Promise.all(
      results.map(async (r) => {
        const insight = await ctx.runQuery(internal.insights.getInsight, { id: r._id });
        if (!insight) return null;
        const source = await ctx.runQuery(internal.sources.getSource, { id: insight.source_id });
        return {
          id: insight._id,
          content: insight.content,
          density_score: insight.density_score,
          source_filename: source?.filename || "Unknown",
          similarity: r._score, // Convex returns _score related to vector similarity
        };
      })
    );
    return insights.filter(i => i !== null);
  },
});
