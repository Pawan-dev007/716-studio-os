import { DATA } from '../content';

/* stays in the corner so nobody takes the demo for a store that delivers */
export default function DemoLabel() {
  if (!DATA.demo) return null;
  const [what, detail] = DATA.demo;
  return <p className="demo"><span>{what}</span><span className="demo-detail">, {detail}</span></p>;
}
