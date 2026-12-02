import { useId, type ComponentPropsWithRef, type ReactNode } from 'react'
import { cx } from './cx'

type Props = ComponentPropsWithRef<'input'> & { label: ReactNode; hint?: ReactNode; error?: ReactNode }

export function TextField({ label, hint, error, id: givenId, className, ...rest }: Props) {
  const autoId = useId()
  const id = givenId ?? autoId
  return (
    <div>
      <label htmlFor={id} className="field-label">{label}</label>
      <input id={id} {...rest} aria-invalid={error ? true : undefined} className={cx('input', className)} />
      {error ? <p className="field-error">{error}</p> : hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  )
}

type SelectProps = ComponentPropsWithRef<'select'> & { label: ReactNode; hint?: ReactNode; error?: ReactNode }
export function SelectField({ label, hint, error, id: givenId, className, children, ...rest }: SelectProps) {
  const autoId = useId()
  const id = givenId ?? autoId
  return (
    <div>
      <label htmlFor={id} className="field-label">{label}</label>
      <select id={id} {...rest} aria-invalid={error ? true : undefined} className={cx('input', className)}>{children}</select>
      {error ? <p className="field-error">{error}</p> : hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  )
}
