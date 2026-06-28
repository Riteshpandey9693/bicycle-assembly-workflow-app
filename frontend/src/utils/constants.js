export const TOKEN_KEY = "token";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const PART_STAGES = {
  PROCUREMENT: "Procurement",
  ASSEMBLY: "Assembly",
  DONE: "Done",
};

export const BICYCLE_STATUS = {
  IN_PROGRESS: "In Progress",
  DONE: "Done",
};
