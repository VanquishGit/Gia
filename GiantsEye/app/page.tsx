import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Briefcase, FileSpreadsheet, BookOpen } from "lucide-react";

export default function Home() {
  return (
    <div className="flex flex-1 flex-col items-center justify-center p-8">
      <div className="max-w-3xl w-full space-y-8">
        <div className="text-center space-y-2">
          <h1 className="text-4xl font-bold tracking-tight">GiantsEye</h1>
          <p className="text-lg text-muted-foreground max-w-md mx-auto">
            Portfolio Construction &amp; Market Analysis for Amazon Wholesale FBA
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card>
            <CardHeader className="pb-3">
              <Briefcase className="h-8 w-8 text-primary mb-2" />
              <CardTitle className="text-lg">Build Portfolio</CardTitle>
              <CardDescription>
                Upload your ranked ASIN workbook and construct optimal brand portfolios.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button asChild className="w-full">
                <Link href="/portfolio">Get Started</Link>
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <FileSpreadsheet className="h-8 w-8 text-primary mb-2" />
              <CardTitle className="text-lg">Exports</CardTitle>
              <CardDescription>
                View and download previously generated portfolio exports.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button variant="outline" asChild className="w-full">
                <Link href="/exports">View Exports</Link>
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <BookOpen className="h-8 w-8 text-primary mb-2" />
              <CardTitle className="text-lg">Documentation</CardTitle>
              <CardDescription>
                Learn how to use GiantsEye and understand the scoring methodology.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button variant="outline" asChild className="w-full">
                <Link href="/docs">Read Docs</Link>
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
