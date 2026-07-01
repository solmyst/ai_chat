"use client";

import { WrappedCover } from "@/components/wrapped/cover";
import { WrappedExecutiveSummary } from "@/components/wrapped/executive-summary";
import { WrappedSnapshot } from "@/components/wrapped/snapshot";
import { WrappedStory } from "@/components/wrapped/story";
import { WrappedCast } from "@/components/wrapped/cast";
import { WrappedRelationshipMap } from "@/components/wrapped/relationship-map";
import { WrappedDna } from "@/components/wrapped/dna";
import { WrappedHiddenPatterns } from "@/components/wrapped/hidden-patterns";
import { WrappedTimeline } from "@/components/wrapped/timeline";
import { WrappedTopicEvolution } from "@/components/wrapped/topic-evolution";
import { WrappedFunniestMoments } from "@/components/wrapped/funniest-moments";
import { WrappedAwards } from "@/components/wrapped/awards";
import { WrappedInterestingStatistics } from "@/components/wrapped/interesting-statistics";
import { WrappedAiInsights } from "@/components/wrapped/ai-insights";
import { WrappedPredictions } from "@/components/wrapped/predictions";
import { WrappedFinalLetter } from "@/components/wrapped/final-letter";
import type { Report, RelationshipGraph } from "@/lib/api";

/** Assembles all 16 Wrapped sections in the fixed narrative order defined in the spec. */
export function WrappedReportView({ report, graph }: { report: Report; graph: RelationshipGraph | null }) {
  const s = report.sections;

  return (
    <div className="flex flex-col">
      <WrappedCover data={s.cover} />
      <WrappedExecutiveSummary data={s.executive_summary} />
      <WrappedSnapshot data={s.group_snapshot} />
      <WrappedStory data={s.conversation_story} />
      <WrappedCast data={s.cast_of_characters} />
      <WrappedRelationshipMap data={s.relationship_map} graph={graph} />
      <WrappedDna data={s.conversation_dna} />
      <WrappedHiddenPatterns data={s.hidden_patterns} />
      <WrappedTimeline data={s.timeline} />
      <WrappedTopicEvolution data={s.topic_evolution} />
      <WrappedFunniestMoments data={s.funniest_moments} />
      <WrappedAwards data={s.awards} />
      <WrappedInterestingStatistics data={s.interesting_statistics} />
      <WrappedAiInsights data={s.ai_insights} />
      <WrappedPredictions data={s.predictions} />
      <WrappedFinalLetter data={s.final_letter} />
    </div>
  );
}
