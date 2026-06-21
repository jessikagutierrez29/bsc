import { IsotipoGenBlanco } from '../assets/logos'

const variants = {
  sidebar: {
    wrapper: 'pointer-events-none absolute inset-0 z-0 overflow-hidden select-none',
    image: 'absolute left-1/2 top-1/2 w-56 max-w-none -translate-x-1/2 -translate-y-1/2 scale-[1.15] opacity-[0.08]',
  },
  content: {
    wrapper: 'pointer-events-none absolute inset-0 z-0 overflow-hidden select-none',
    image: 'absolute left-1/2 top-[38vh] w-[min(520px,82vw)] max-w-none -translate-x-1/2 -translate-y-1/2 scale-[1.15] opacity-[0.08]',
  },
}

export default function Watermark({ variant = 'content', className = '' }) {
  const styles = variants[variant] || variants.content

  return (
    <div aria-hidden="true" className={`${styles.wrapper} ${className}`}>
      <img
        src={IsotipoGenBlanco}
        alt=""
        draggable="false"
        className={`${styles.image} pointer-events-none select-none`}
      />
    </div>
  )
}
