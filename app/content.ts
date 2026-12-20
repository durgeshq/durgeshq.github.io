import academicProfile from "../content/academic-profile.json";

/** Shared source for the website and the downloadable academic CV. */
export const {
  profile,
  about,
  upcomingProgrammes,
  consultancy,
  publications,
  thesis,
  outreach,
  talks,
  blogArchiveUrl,
  mathAiFeaturedPost,
  mathAiAdditionalPosts,
  mathAi,
} = academicProfile;

export type Publication = (typeof publications)[number];
