import { Fragment } from 'react';
import type { Link } from '../content';
import { Arrow, Scribble } from './Icons';

/* lines of one heading, with a <br> between them */
export const Lines = ({ lines }: { lines: string[] }) => (
  <>{lines.map((l, i) => <Fragment key={i}>{i > 0 && <br />}{l}</Fragment>)}</>
);

/* small pill button; its fill grows out of the arrow dot on hover */
export const Cta = ({ link: [text, href], mod = '' }: { link: Link; mod?: string }) => (
  <a className={`cta ${mod}`} href={href} {...(href.startsWith('http') ? { target: '_blank', rel: 'noreferrer' } : {})}><span>{text}</span><span className="cta-dot"><Arrow /></span></a>
);

/* nav pill (a link) or filter pill (a button); a scribble fills it on hover */
export const ChipLink = ({ text, href }: { text: string; href: string }) => (
  <a className="chip" href={href}><Scribble /><span>{text}</span></a>
);
export const ChipButton = ({ text, pressed, filter }: { text: string; pressed: boolean; filter: string }) => (
  <button type="button" className="chip" aria-pressed={pressed} data-filter={filter}><Scribble /><span>{text}</span></button>
);

/* section head: small label at the left edge, title in the centre */
export const SecHead = ({ label, title }: { label: string; title: string[] }) => (
  <div className="sec-head"><p className="label">{label}</p><h2 className="h-sec"><Lines lines={title} /></h2></div>
);
