import {
  LayoutDashboard,
  Briefcase,
  Settings,
  FileSpreadsheet,
  BookOpen,
  type LucideIcon,
} from "lucide-react";

export interface NavLink {
  title: string;
  href: string;
  icon: LucideIcon;
  description?: string;
}

export interface NavGroup {
  label: string;
  links: NavLink[];
}

export const navGroups: NavGroup[] = [
  {
    label: "Main",
    links: [
      {
        title: "Dashboard",
        href: "/",
        icon: LayoutDashboard,
        description: "Overview and quick actions",
      },
      {
        title: "Portfolio Builder",
        href: "/portfolio",
        icon: Briefcase,
        description: "Build and analyse portfolios",
      },
    ],
  },
  {
    label: "Data",
    links: [
      {
        title: "Exports",
        href: "/exports",
        icon: FileSpreadsheet,
        description: "Download generated reports",
      },
    ],
  },
  {
    label: "Reference",
    links: [
      {
        title: "Documentation",
        href: "/docs",
        icon: BookOpen,
        description: "How to use GiantsEye",
      },
      {
        title: "Settings",
        href: "/settings",
        icon: Settings,
        description: "Application settings",
      },
    ],
  },
];
