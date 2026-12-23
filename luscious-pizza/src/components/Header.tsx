import { DATA } from '../content';
import { Wordmark } from './Brand';
import { ChipLink, Cta, Lines } from './Ui';

export default function Header() {
  const d = DATA.header;
  return (
    <header className="hd">
      <nav className="hd-nav" aria-label="Main">{d.nav.map(([t, h]) => <ChipLink key={h} text={t} href={h} />)}</nav>
      <a className="hd-logo" href="#top"><Wordmark /></a>
      <div className="hd-end"><p className="hd-hours t-micro"><Lines lines={d.hours} /></p><Cta link={d.cta} /></div>
    </header>
  );
}
