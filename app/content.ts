import academicProfile from "../content/academic-profile.json";

/** Shared source for the website and the downloadable academic CV. */
export const {
  profile,
  about,
  upcomingProgrammes,
  publications,
  thesis,
  outreach,
  talks,
  mathAiIntro,
  mathAiFeaturedPost,
  mathAiAdditionalPosts,
  mathAi,
  openContexts,
  workInProgress,
} = academicProfile;

export type Publication = (typeof publications)[number];
