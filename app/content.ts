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
  mathAiFeaturedPost,
  mathAiAdditionalPosts,
  mathAi,
} = academicProfile;

export type Publication = (typeof publications)[number];
